import unittest

from abyss import Case
from abyss.replay import replay


class Replay(unittest.TestCase):
    def setUp(self):
        self.case = Case.load("cases/echo.json")
        self.doc = {"model": self.case.identity, "budget": 3, "question": "archive",
                    "observations": [{"probe": "ping", "answer": False},
                                     {"probe": "disk_n", "answer": True}]}

    def test_import(self):
        result = replay(self.case, self.doc)
        self.assertEqual(result["answer"]["status"], "true")
        self.assertEqual(result["budget"]["spent"], 3)

    def test_model_binding(self):
        for patch in [dict(model="wrong"), dict(budget=None),
                      dict(observations=[self.doc["observations"][0]] * 2),
                      dict(observations=[dict(probe="ping", answer=1)])]:
            with self.assertRaises(ValueError):
                replay(self.case, {**self.doc, **patch})
