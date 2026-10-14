from io import StringIO
import json
from pathlib import Path
import unittest

from abyss.server import serve


class Stdio(unittest.TestCase):
    def test_isolation_and_validation(self):
        def message(i, method, params):
            return {"jsonrpc": "2.0", "id": i, "method": method, "params": params}

        def explore(i, observations):
            return message(i, "tools/call", {"name": "explore", "arguments": {
                "question": "archive", "observations": observations}})

        requests = [
            message(1, "initialize", {}),
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            message(2, "tools/list", {}),
            explore(3, {"ping": False, "disk_n": True}),
            explore(4, {}),
            explore(5, {"ping": 1}),
            message(6, "not-supported", {}),
        ]
        source = StringIO("bad input\n" + "\n".join(map(json.dumps, requests)))
        output = StringIO()
        serve(Path("cases/echo.json").read_text(), source, output)
        rows = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(len(rows), 7)
        self.assertEqual(rows[0]["error"]["code"], -32700)
        self.assertEqual(len(rows[2]["result"]["tools"]), 3)
        self.assertEqual(rows[3]["result"]["structuredContent"]["answer"]["status"], "true")
        self.assertEqual(rows[4]["result"]["structuredContent"]["answer"]["status"], "split")
        self.assertTrue(rows[5]["result"]["isError"])
        self.assertEqual(rows[6]["error"]["code"], -32601)
