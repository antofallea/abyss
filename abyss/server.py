"""Read-only stdio tools, restricted to the case selected at startup."""

from .case import Case
from .replay import replay


def server(case_text):
    try:
        from mcp.server.fastmcp import FastMCP
        from pydantic import StrictBool, StrictInt
    except ImportError as exc:
        raise ValueError("install the optional mcp extra for the stdio server") from exc
    from rift import loads

    case = Case(loads(case_text))
    app = FastMCP("ABYSS", instructions="Use describe_case first. Observations are hypothetical.")

    def evaluate(question, observations, budget):
        # Each tool call gets a fresh arena and a disposable journal.
        fresh = Case(loads(case_text))
        snapshot = {"model": case.identity, "question": question,
                    "budget": case.budget if budget is None else budget,
                    "observations": [{"probe": k, "answer": v} for k, v in observations.items()]}
        return replay(fresh, snapshot)

    @app.tool()
    def describe_case() -> dict:
        """List the questions, measurements and costs in this case."""
        return {"title": case.title, "context": case.context, "model": case.identity,
                "budget": case.budget,
                "questions": {q: case.label("questions", q) for q in case.questions},
                "probes": {p.name: {"prompt": p.prompt, "cost": p.cost}
                           for p in case.probes.values()}}

    @app.tool()
    def explore(question: str, observations: dict[str, StrictBool],
                budget: StrictInt | None = None) -> dict:
        """Explain a question under proposed observations and compute a minimax plan."""
        return evaluate(question, observations, budget)

    @app.tool()
    def preview_probe(question: str, observations: dict[str, StrictBool],
                      probe: str, budget: StrictInt | None = None) -> dict:
        """Simulate both outcomes of a previously unmeasured probe without writing anything."""
        if probe in observations or probe not in case.probes:
            raise ValueError("choose a known, unmeasured probe")
        return {key: evaluate(question, {**observations, probe: bit}, budget)
                for key, bit in (("yes", True), ("no", False))}

    return app
