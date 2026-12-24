"""Standalone fictional offline personal lab."""
import re
import sqlite3
def tokens(value):
    return set(re.findall(r"[a-z0-9][a-z0-9+#.-]*", value.lower()))
class Notes:
    """SQLite-backed retrieval; extracts original source text; no invented answers."""
    def __init__(self, path=":memory:"):
        self.db=sqlite3.connect(path)
        self.db.execute("create table if not exists notes (id text primary key, title text, body text)")
    def close(self):
        self.db.close()
    def add(self, id, title, body):
        if not all(isinstance(x,str) and x.strip() for x in (id,title,body)):
            raise ValueError("Notes require id, title and body")
        with self.db:
            self.db.execute("insert into notes values (?, ?, ?) on conflict(id) do update set title=excluded.title, body=excluded.body",(id,title,body))
    def query(self, question, limit=3):
        if type(limit) is not int or limit<1: raise ValueError("limit must be positive")
        q=tokens(question)
        hits=[]
        for id,title,body in self.db.execute("select id,title,body from notes"):
            score=len(q & tokens(title+" "+body))
            if score: hits.append({"source":id,"title":title,"excerpt":body,"score":score})
        return sorted(hits,key=lambda x:(-x["score"],x["source"]))[:limit]
    def answer(self, question):
        hits=self.query(question)
        return {"answer":"\n".join(f'[{x["source"]}] {x["excerpt"]}' for x in hits) if hits else "No supporting notes found.", "sources":[x["source"] for x in hits],"mode":"extractive retrieval; no LLM"}
