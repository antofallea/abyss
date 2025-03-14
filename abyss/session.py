"""Join immutable case data, observation histories and decision policies."""

from dataclasses import asdict

from parallax import plan
from strata import Ledger

from .case import Case


class Session:
    def __init__(self, case: Case, path=":memory:"):
        self.case = case
        self.log = Ledger(path, case.identity)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.log.close()

    def observe(self, name, answer, *, source, expected, branch="main"):
        if name not in self.case.probes:
            raise ValueError(f"unknown probe: {name}")
        # Logging an external reading never purchases or runs a measurement.
        return self.log.observe(name, answer, source=source, expected=expected, branch=branch)

    def snapshot(self, revision):
        state = self.case.base
        for event in self.log.active(revision):
            probe = self.case.probes[event.probe]
            state = state.assume(f"@{event.revision}", probe.expr, event.answer)
        return state

    def report(self, question, *, branch="main", revision=None, budget=None, tree=False):
        if revision is None:
            revision = self.log.head(branch)
        if question not in self.case.questions:
            raise ValueError(f"unknown question: {question}")
        limit = self.case.budget if budget is None else budget
        if type(limit) is not int or limit < 0:
            raise ValueError("budget must be a nonnegative integer")
        path = self.log.history(revision)
        state = self.snapshot(revision)
        spent = sum(self.case.probes[e.probe].cost for e in path if e.probe is not None)
        remaining = max(limit - spent, 0)
        expr = self.case.questions[question]
        decision = plan(state, expr, self.case.probes.values(), budget=remaining)
        return {
            "case": self.case.title,
            "model": self.case.identity,
            "revision": revision,
            "question": self.case.label("questions", question),
            "answer": state.ask(expr, explain=True),
            "policy": decision.report(tree=tree),
            "budget": {"limit": limit, "spent": spent, "remaining": remaining},
            "history": [asdict(event) for event in path],
        }

    def compare(self, question, before, after):
        left = self.report(question, revision=before)
        right = self.report(question, revision=after)
        return {"evidence": self.log.diff(before, after),
                "before": left["answer"], "after": right["answer"],
                "change_in_worlds": right["answer"]["worlds"] - left["answer"]["worlds"]}
