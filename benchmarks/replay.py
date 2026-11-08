"""Evaluate all simulated worlds and all fixed measurement subsets in each case."""

import itertools
import json
from pathlib import Path

from abyss import Case
from abyss.atlas import atlas


def compare(case, index):
    points = case["worlds"]
    probes = case["probes"]
    inputs = [p["cost"] for p in probes]
    start = "-" * len(inputs)
    initial = case["states"][start][index]
    costs = []
    for world in points:
        key = start
        price = 0
        while True:
            result = case["states"][key][index]
            if result["next"] != "ask":
                break
            j = result["probe"]
            price += inputs[j]
            assert key[j] == "-"
            key = key[:j] + world["probes"][j] + key[j+1:]
        if result["next"] == "unobservable":
            continue
        assert result["status"] == ("true" if world["answers"][index] == "1" else "false")
        costs.append(price)

    def separates(subset):
        groups = {}
        for world in points:
            key = tuple(world["probes"][j] for j in subset)
            target = world["answers"][index]
            if groups.setdefault(key, target) != target:
                return False
        return True

    fixed = min((sum(inputs[j] for j in group) for size in range(len(inputs) + 1)
                 for group in itertools.combinations(range(len(inputs)), size)
                 if separates(group)), default=None)
    adaptive = max(costs, default=None)
    assert adaptive == initial["worst"]
    if points:
        assert (fixed is None) == (adaptive is None)
    if adaptive is not None:
        assert adaptive <= fixed
    return {"question": case["questions"][index]["id"], "worlds": len(points),
            "resolved": len(costs), "worst_adaptive": adaptive, "cheapest_fixed": fixed,
            "initial": initial["next"]}


def main():
    report = {}
    for path in sorted(Path("cases").glob("*.json")):
        case = atlas(Case.load(path))
        report[path.stem] = [compare(case, i) for i in range(len(case["questions"]))]
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
