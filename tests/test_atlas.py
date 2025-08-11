import unittest

from abyss import Case
from abyss.atlas import atlas


class AllViews(unittest.TestCase):
    def test_every_visible_point_and_transition(self):
        for name in ("echo", "twins", "relay"):
            data = atlas(Case.load(f"cases/{name}.json"))
            for readings, answers in data["states"].items():
                visible = {i: w for i, w in enumerate(data["worlds"])
                           if all(b == "-" or b == w["probes"][j] for j, b in enumerate(readings))}
                for k, result in enumerate(answers):
                    self.assertEqual(len(visible), result["yes"] + result["no"])
                    yes = sum(w["answers"][k] == "1" for w in visible.values())
                    self.assertEqual(yes, result["yes"])
                    for i, target in zip(result["pair"], "10"):
                        if i is not None:
                            self.assertEqual(visible[i]["answers"][k], target)
                    if result["next"] == "ask":
                        j = result["probe"]
                        self.assertEqual(readings[j], "-")
                        children = [data["states"][readings[:j] + bit + readings[j + 1:]][k]
                                    for bit in "01"]
                        cost = data["probes"][j]["cost"] + max(c["worst"] for c in children)
                        self.assertEqual(cost, result["worst"])
