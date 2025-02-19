import unittest
from pathlib import Path

from abyss.case import Case
from rift import loads


class CaseParsing(unittest.TestCase):
    def test_load(self):
        case = Case.load("cases/echo.json")
        self.assertEqual(case.base.count, 12)
        self.assertEqual(case.label("probes", "disk_i"), "Disco di IRIS")
        self.assertEqual(case.identity, Case.load("cases/echo.json").identity)

    def test_reject_invalid(self):
        data = loads(Path("cases/echo.json").read_text())
        for patch in [dict(budget=True), dict(labels={"typo": {}}),
                      dict(rules={"@1": True}), dict(questions={"x": "typo"}),
                      dict(probes={"p": {"expr": "broken", "cost": 1}})]:
            with self.assertRaises(ValueError):
                Case({**data, **patch})
