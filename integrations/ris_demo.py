"""Create two genuine RIS signatures sharing two relationships."""

import json
from pathlib import Path

from abyss import Session
from abyss.bridges import identity_case
from rift import loads

try:
    from ris.relational_identity import RelationalIdentityStructure
except ModuleNotFoundError as exc:
    if exc.name != "ris":
        raise
    from src.relational_identity import RelationalIdentityStructure


def main():
    graph = RelationalIdentityStructure(auto_merge=False, verbose=False)
    nodes = [graph.insert({"type": "vehicle", "name": label}) for label in ("A", "B")]
    for rel in ("buoy", "channel"):
        target = graph.insert({"type": rel})
        for node in nodes:
            graph.connect(node, target, rel)
    case, pair = identity_case(graph, *nodes, loads(Path("cases/twins.json").read_text()))
    with Session(case) as mission:
        before = mission.report("duplicate")
        mission.observe("apart", True, source="simulated sonar", expected=0)
        after = mission.report("duplicate")
        assert before["answer"]["status"] == "split"
        assert after["answer"]["status"] == "false"
        assert not graph.aliases
        print(json.dumps({"candidate": pair, "before": before["answer"],
                          "after": after["answer"], "aliases": graph.aliases}, indent=2))


if __name__ == "__main__":
    main()
