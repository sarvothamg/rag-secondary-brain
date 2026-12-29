"""Small local semantic retrieval and generation lab. No external inference API."""
import json
import math
import sqlite3

class VectorNotes:
    """Persist normalized embeddings in SQLite; exact cosine search for small labs."""
    def __init__(self, path, embed, model_id):
        self.db = sqlite3.connect(path)
        self.embed = embed
        self.model_id = model_id
        self.db.execute("CREATE TABLE IF NOT EXISTS vectors (id TEXT PRIMARY KEY, body TEXT NOT NULL, model TEXT NOT NULL, vector TEXT NOT NULL)")

    @staticmethod
    def normalize(values):
        v = [float(x) for x in values]
        norm = math.sqrt(sum(x*x for x in v))
        if not v or not math.isfinite(norm) or norm == 0:
            raise ValueError("Invalid embedding")
        return [x/norm for x in v]

    def add(self, source, text):
        if not source.strip() or not text.strip():
            raise ValueError("Source and text required")
        vector = self.normalize(self.embed(text))
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO vectors VALUES (?, ?, ?, ?)", (source, text, self.model_id, json.dumps(vector)))

    def retrieve(self, question, limit=2, min_score=0.25):
        if not question.strip() or type(limit) is not int or limit < 1 or not -1 <= min_score <= 1:
            raise ValueError("Invalid query")
        query = self.normalize(self.embed(question))
        hits = []
        for source, body, model, raw in self.db.execute("SELECT * FROM vectors"):
            if model != self.model_id:
                continue
            vector = self.normalize(json.loads(raw))
            if len(query) != len(vector):
                raise ValueError("Embedding dimensions differ")
            score = sum(a*b for a,b in zip(query, vector))
            if score >= min_score:
                hits.append({"source":source,"body":body,"score":score})
        return sorted(hits, key=lambda x:(-x["score"],x["source"]))[:limit]

    def answer(self, question, generate, **search):
        hits = self.retrieve(question, **search)
        if not hits:
            return {"answer":"No supporting notes found.","sources":[],"generated":False}
        context = "\n".join(f"[{h['source']}] {h['body']}" for h in hits)
        return {"answer":generate(question, context),"sources":[h["source"] for h in hits],"generated":True}

    def close(self):
        self.db.close()
