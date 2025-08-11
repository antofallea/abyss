"""Generate all small scenario views offline. The browser only selects a view."""

import itertools

from parallax import plan
from rift import LimitExceeded, compile_expr

from .case import Case


def _worlds(case):
    d = case.base.diagram
    terms = [compile_expr(d, expr) for expr in case.questions.values()]
    tests = [compile_expr(d, item.expr) for item in case.probes.values()]
    for bits in itertools.product("01", repeat=len(d.names)):
        root = case.base.root
        for atom, bit in zip(d.names, bits):
            term = d.atom(atom)
            root = d.ite(term, root, 0) if bit == "1" else d.ite(term, 0, root)
            if not root:
                break
        if root:
            yield {"bits": "".join(bits),
                   "answers": "".join(str(int(bool(d.both(root, t)))) for t in terms),
                   "probes": "".join(str(int(bool(d.both(root, t)))) for t in tests)}


def atlas(case: Case):
    names = case.base.diagram.names
    probes = list(case.probes.values())
    if len(names) > 8 or len(probes) > 5 or len(case.questions) > 8:
        raise LimitExceeded("offline view allows up to 8 atoms, 5 probes and 8 questions")
    worlds = list(_worlds(case))
    index = {world["bits"]: i for i, world in enumerate(worlds)}

    def world_id(assignment):
        if assignment is None:
            return None
        return index["".join(str(int(assignment[name])) for name in names)]

    def view(state, expr):
        answer = state.ask(expr, explain=True)
        policy = plan(state, expr, probes)
        pair = policy.blind_pair or answer["witnesses"]
        return {"status": answer["status"], "yes": answer["yes"], "no": answer["no"],
                "pair": [world_id(pair["yes"]), world_id(pair["no"])],
                "core": answer.get("core", []), "next": policy.status,
                "probe": probes.index(policy.probe) if policy.probe else None,
                "worst": policy.worst}

    states = {}
    for readings in itertools.product("-01", repeat=len(probes)):
        state = case.base
        for bit, probe in zip(readings, probes):
            if bit != "-":
                state = state.assume(f"@{probe.name}", probe.expr, bit == "1")
        states["".join(readings)] = [view(state, expr) for expr in case.questions.values()]

    return {
        "title": case.title, "context": case.context, "model": case.identity,
        "budget": case.budget, "atoms": [case.label("atoms", a) for a in names],
        "questions": [{"id": q, "title": case.label("questions", q)} for q in case.questions],
        "rules": {k: case.label("rules", k) for k, _ in case.base.rules},
        "probes": [{"id": p.name, "name": case.label("probes", p.name),
                    "prompt": p.prompt or p.name, "cost": p.cost} for p in probes],
        "worlds": worlds, "states": states,
    }
