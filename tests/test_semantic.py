import tempfile
import unittest
from pathlib import Path
from semantic_rag import VectorNotes

def embed(text):
    return [1,0] if text in ("backup","recover") else [0,1]

class SemanticTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)/"db"
        self.db = VectorNotes(self.path,embed,"fixture")
        self.db.add("A","backup")
        self.db.add("B","network")
    def tearDown(self):
        self.db.close()
        self.temp.cleanup()
    def test_retrieve(self):
        self.assertEqual(self.db.retrieve("recover")[0]["source"],"A")
    def test_grounding_context(self):
        r=self.db.answer("recover",lambda q,c:c)
        self.assertEqual(r["sources"],["A"])
        self.assertEqual(r["answer"],"[A] backup")
    def test_abstains(self):
        self.db.add("B","backup")
        self.assertFalse(self.db.answer("network",lambda *_:self.fail("generation forbidden"))["generated"])
    def test_persistence(self):
        self.db.close()
        self.db=VectorNotes(self.path,embed,"fixture")
        self.assertEqual(self.db.retrieve("recover")[0]["source"],"A")
    def test_invalid_embedding(self):
        with self.assertRaises(ValueError): VectorNotes.normalize([0,0])
    def test_model_mismatch(self):
        self.db.close()
        self.db=VectorNotes(self.path,embed,"other")
        self.assertEqual(self.db.retrieve("recover"),[])
