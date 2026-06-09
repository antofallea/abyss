import json
import subprocess
import unittest


class Reproduce(unittest.TestCase):
    def test_browser_export_through_cli(self):
        result = subprocess.run(["./run", "replay", "cases/echo.json", "demo/scenario.json"],
                                capture_output=True, check=True, text=True)
        report = json.loads(result.stdout)
        self.assertEqual(report["answer"]["status"], "true")
        self.assertEqual(report["answer"]["worlds"], 2)
        self.assertEqual(report["budget"]["spent"], 3)
