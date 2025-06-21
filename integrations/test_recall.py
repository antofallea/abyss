import importlib.util
import unittest

from abyss import Case, Session
from abyss.bridges import chronoweave_recall


@unittest.skipUnless(importlib.util.find_spec("chronoweave"), "optional ChronoWeave")
class Recall(unittest.TestCase):
    def test_only_active_evidence(self):
        with Session(Case.load("cases/echo.json")) as s:
            a = s.observe("ping", False, source="sonar", expected=0)
            b = s.observe("disk_n", True, source="disk", expected=a)
            c = s.log.retract(a, source="review", expected=b)
            self.assertEqual([x["ref"] for x in chronoweave_recall(s, c, "disco")], ["@2"])
            self.assertEqual(len(chronoweave_recall(s, b, "disco")), 2)
            self.assertEqual(chronoweave_recall(s, 0, "disco"), [])
