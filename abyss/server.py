"""Serial, read-only MCP tools on stdin/stdout. The case is fixed at startup."""

import json
import sys

from rift import LimitExceeded, loads

from .case import Case
from .replay import replay


def describe(case):
    return {"title": case.title, "context": case.context, "model": case.identity,
            "budget": case.budget,
            "questions": {q: case.label("questions", q) for q in case.questions},
            "probes": {p.name: {"prompt": p.prompt, "cost": p.cost}
                       for p in case.probes.values()}}


def definitions(case):
    inputs = {
        "question": {"type": "string", "enum": list(case.questions)},
        "observations": {"type": "object", "additionalProperties": {"type": "boolean"}},
        "budget": {"type": "integer", "minimum": 0},
    }

    def tool(name, description, properties, required):
        return {"name": name, "description": description,
                "inputSchema": {"type": "object", "properties": properties,
                                "required": required, "additionalProperties": False}}

    return [
        tool("describe_case", "List questions, measurements and costs.", {}, []),
        tool("explore", "Explain a simulated case and plan the next measurements.",
             inputs, ["question", "observations"]),
        tool("preview_probe", "Simulate both outcomes of one unmeasured probe.",
             {**inputs, "probe": {"type": "string"}}, ["question", "observations", "probe"]),
    ]


def invoke(case, name, args):
    specs = {item["name"]: item["inputSchema"] for item in definitions(case)}
    if not isinstance(name, str) or name not in specs or not isinstance(args, dict):
        raise ValueError("unknown tool or invalid arguments")
    spec = specs[name]
    if set(spec["required"]) - args.keys() or args.keys() - spec["properties"].keys():
        raise ValueError("unexpected or missing arguments")
    if name == "describe_case":
        return describe(case)
    readings = args["observations"]
    if not isinstance(readings, dict):
        raise ValueError("observations must map probe names to booleans")

    def evaluate(values):
        return replay(case, {"model": case.identity, "question": args["question"],
                             "budget": args.get("budget", case.budget),
                             "observations": [{"probe": k, "answer": v} for k, v in values.items()]})

    if name == "explore":
        return evaluate(readings)
    probe = args["probe"]
    if not isinstance(probe, str) or probe in readings or probe not in case.probes:
        raise ValueError("choose a known, unmeasured probe")
    return {key: evaluate({**readings, probe: bit}) for key, bit in (("yes", True), ("no", False))}


def error(code, message, request_id=None):
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def dispatch(text, request):
    if (not isinstance(request, dict) or request.get("jsonrpc") != "2.0"
            or not isinstance(request.get("method"), str)):
        return error(-32600, "Invalid request")
    if "id" not in request:
        return None
    rid = request["id"]
    method = request["method"]
    params = request.get("params", {})
    if not isinstance(params, dict):
        return error(-32602, "Expected named parameters", rid)
    if method == "initialize":
        result = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}},
                  "serverInfo": {"name": "abyss", "version": "0.1.0"}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": definitions(Case(loads(text)))}
    elif method == "tools/call":
        try:
            # Fresh diagram arena and journal for every simulation.
            data = invoke(Case(loads(text)), params.get("name"), params.get("arguments", {}))
            result = {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}],
                      "structuredContent": data, "isError": False}
        except (ValueError, LimitExceeded, RecursionError) as exc:
            result = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
    else:
        return error(-32601, "Method not found", rid)
    return {"jsonrpc": "2.0", "id": rid, "result": result}


def serve(text, source=None, output=None):
    Case(loads(text))
    for line in source if source is not None else sys.stdin:
        try:
            answer = dispatch(text, loads(line))
        except (ValueError, RecursionError):
            answer = error(-32700, "Invalid JSON")
        if answer is not None:
            print(json.dumps(answer, ensure_ascii=False), file=output or sys.stdout, flush=True)
