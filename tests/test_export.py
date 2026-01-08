import unittest

from abyss import Case
from abyss.export import render


class Export(unittest.TestCase):
    def test_safely_embed_user_text(self):
        title = "</script><script>window.injected = 1</script>"
        case = Case({"atoms": [], "rules": {}, "probes": {}, "questions": {"a": True},
                     "budget": 0, "title": title})
        page = render([case])
        self.assertNotIn(title, page)
        self.assertIn(r"\u003c/script\u003e", page)
        self.assertNotIn("/*DATA*/", page)
        self.assertNotIn(" innerHTML", page)
