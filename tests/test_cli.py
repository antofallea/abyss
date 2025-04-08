import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class EndToEnd(unittest.TestCase):
    def test_journal(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / "missions.sqlite")
            def run(*args, fail=False):
                result = subprocess.run(["./run", "--db", db, *args], text=True,
                                        capture_output=True)
                self.assertEqual(result.returncode, 2 if fail else 0, result.stderr)
                if not fail:
                    return json.loads(result.stdout)

            file = "cases/echo.json"
            run("observe", file, "ping", "yes", "--expected", "0", "--source", "test")
            run("observe", file, "ping", "no", "--expected", "0", "--source", "test", fail=True)
            run("fork", file, "alt", "1")
            run("--branch", "alt", "observe", file, "disk_i", "yes",
                "--expected", "1", "--source", "test")
            self.assertEqual(run("branches", file), {"alt": 2, "main": 1})
            self.assertEqual(run("ask", file, "archive")["answer"]["status"], "split")
            self.assertEqual(run("diff", file, "archive", "1", "2")["after"]["status"], "true")
            run("--branch", "alt", "retract", file, "2", "--expected", "2", "--source", "test")
            self.assertEqual(run("ask", file, "archive", "--at", "3")["answer"]["status"], "split")
