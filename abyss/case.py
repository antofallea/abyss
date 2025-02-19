"""One portable case document binds rules, questions, probes and labels."""

import hashlib
import json
from pathlib import Path

from parallax import read_probes
from rift import Snapshot, compile_expr, loads


class Case:
    def __init__(self, data):
        if not isinstance(data, dict):
            raise ValueError("case must be a JSON object")
        required = {"atoms", "rules", "questions", "probes", "budget", "title"}
        allowed = required | {"context", "labels"}
        if required - data.keys() or data.keys() - allowed:
            raise ValueError(f"missing {sorted(required - data.keys())}, "
                             f"unexpected {sorted(data.keys() - allowed)}")
        self.title = data["title"]
        self.context = data.get("context", "")
        if not all(isinstance(s, str) for s in (self.title, self.context)) or not self.title.strip():
            raise ValueError("invalid title or context")
        self.budget = data["budget"]
        if type(self.budget) is not int or self.budget < 0:
            raise ValueError("budget must be a nonnegative integer")
        self.base = Snapshot.create(data["atoms"], data["rules"])
        if any(name.startswith("@") for name in data["rules"]):
            raise ValueError("rule labels starting with @ are reserved for observations")
        self.questions = data["questions"]
        if not isinstance(self.questions, dict) or not self.questions:
            raise ValueError("expected named questions")
        self.probes = {p.name: p for p in read_probes(data["probes"])}
        if len(self.probes) > 12:
            raise ValueError("expected at most twelve probes")
        for name, expr in self.questions.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("invalid question name")
            compile_expr(self.base.diagram, expr)
        for probe in self.probes.values():
            if len(probe.name) > 256:
                raise ValueError("probe name too long")
            compile_expr(self.base.diagram, probe.expr)
        self.labels = data.get("labels", {})
        if not isinstance(self.labels, dict):
            raise ValueError("labels must be an object")
        for group, items in self.labels.items():
            if (group not in {"atoms", "questions", "rules", "probes"}
                    or not isinstance(items, dict)
                    or any(key not in data[group] or not isinstance(label, str)
                           for key, label in items.items())):
                raise ValueError(f"invalid labels: {group}")
        canonical = json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False)
        self.identity = hashlib.sha256(canonical.encode()).hexdigest()

    @classmethod
    def load(cls, path):
        return cls(loads(Path(path).read_text(encoding="utf-8")))

    def label(self, group, name):
        return self.labels.get(group, {}).get(name, name)
