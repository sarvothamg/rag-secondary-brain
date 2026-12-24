import json, unittest
from pathlib import Path
from lab import *
from demo import run
DATA=json.loads(Path("examples/fictional_input.json").read_text())
class TestLab(unittest.TestCase):
    def test_notes(self):
        n=Notes()
        try:
            n.add("1","TLS","Use certificate validation")
            self.assertEqual(n.answer("certificate")["sources"],["1"])
            self.assertEqual(n.answer("unknown")["sources"],[])
        finally:n.close()
    def test_notes_update(self):
        n=Notes()
        try:
            n.add("1","old","old");n.add("1","new","new")
            self.assertEqual(n.query("old"),[]);self.assertEqual(len(n.query("new")),1)
        finally:n.close()
    def test_demo(self):
        before=json.dumps(DATA,sort_keys=True)
        self.assertIsNotNone(run(DATA))
        self.assertEqual(json.dumps(DATA,sort_keys=True),before)
