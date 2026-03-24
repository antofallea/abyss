"""Evaluate an exported scenario in a disposable journal."""

from .case import Case
from .session import Session


def replay(case: Case, snapshot: dict):
    fields = {"model", "question", "observations", "budget"}
    if not isinstance(snapshot, dict) or set(snapshot) != fields:
        raise ValueError("expected model, question, budget and observations")
    if snapshot["model"] != case.identity:
        raise ValueError("scenario belongs to a different case or revision")
    if type(snapshot["budget"]) is not int or snapshot["budget"] < 0:
        raise ValueError("expected a nonnegative budget")
    if not isinstance(snapshot["question"], str):
        raise ValueError("expected a named question")
    entries = snapshot["observations"]
    if not isinstance(entries, list) or len(entries) > len(case.probes):
        raise ValueError("expected one reading at most per probe")
    with Session(case) as mission:
        seen = set()
        revision = 0
        for item in entries:
            if not isinstance(item, dict) or item.keys() != {"probe", "answer"}:
                raise ValueError("expected a probe and a boolean answer")
            name = item["probe"]
            if not isinstance(name, str) or name in seen:
                raise ValueError("each probe name must occur once")
            seen.add(name)
            revision = mission.observe(name, item["answer"], source="simulation",
                                       expected=revision)
        return mission.report(snapshot["question"], budget=snapshot["budget"], tree=True)
