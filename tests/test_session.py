import unittest

from abyss import Case, Session


class Missions(unittest.TestCase):
    def setUp(self):
        self.s = Session(Case.load("cases/echo.json"))
        self.addCleanup(self.s.log.close)

    def test_adaptive_observations(self):
        s = self.s
        self.assertEqual(s.report("archive")["policy"]["probe"], "ping")
        rev = s.observe("ping", False, source="sonar", expected=0)
        self.assertEqual(s.report("archive")["policy"]["probe"], "disk_n")
        last = s.observe("disk_n", True, source="disk", expected=rev)
        result = s.report("archive")
        self.assertEqual(result["answer"]["status"], "true")
        self.assertEqual(result["budget"]["remaining"], 0)
        self.assertEqual(result["answer"]["worlds"], 2)
        self.assertEqual(s.compare("archive", 0, last)["change_in_worlds"], -10)

    def test_branch_replay_and_accounting(self):
        r = self.s.observe("ping", True, source="sonar", expected=0)
        self.s.log.fork("what-if", r)
        bad = self.s.observe("ping", False, source="other", expected=r, branch="what-if")
        report = self.s.report("archive", branch="what-if")
        self.assertEqual(report["answer"]["status"], "conflict")
        self.assertEqual(report["answer"]["core"], ["@1", "@2"])
        self.s.log.retract(bad, expected=bad, branch="what-if", source="review")
        self.assertEqual(self.s.report("archive", branch="what-if")["policy"]["status"], "over_budget")
        self.assertEqual(self.s.report("archive")["policy"]["status"], "ask")

    def test_unknown_probe_writes_nothing(self):
        with self.assertRaises(ValueError):
            self.s.observe("ghost", False, source="sensor", expected=0)
        self.assertEqual(self.s.log.head(), 0)
