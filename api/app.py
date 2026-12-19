import os, hashlib, math
from fastapi import FastAPI
from pydantic import BaseModel
import psycopg
from prometheus_client import Counter, make_asgi_app

app = FastAPI(title="pgvector semantic search")
app.mount("/metrics", make_asgi_app())
SEARCHES = Counter("rag_searches_total", "Search requests")
DIM = 64

def embed(text: str):
    # Deterministic hashing embedder for the demo; swap with a real model in production.
    v = [0.0]*DIM
    for tok in text.lower().split():
        h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
        v[h % DIM] += 1.0
    n = math.sqrt(sum(x*x for x in v)) or 1.0
    return [x/n for x in v]

def conn():
    return psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)

@app.on_event("startup")
def init():
    with conn() as c:
        c.execute("CREATE EXTENSION IF NOT EXISTS vector")
        c.execute(f"CREATE TABLE IF NOT EXISTS docs (id serial PRIMARY KEY, text text, embedding vector({DIM}))")
        c.execute("CREATE INDEX IF NOT EXISTS docs_hnsw ON docs USING hnsw (embedding vector_cosine_ops)")

class Doc(BaseModel): text: str

@app.post("/ingest")
def ingest(doc: Doc):
    with conn() as c:
        c.execute("INSERT INTO docs (text, embedding) VALUES (%s, %s::vector)", (doc.text, str(embed(doc.text))))
    return {"status": "ingested"}

@app.get("/search")
def search(q: str, k: int = 3):
    SEARCHES.inc()
    with conn() as c:
        rows = c.execute(
            "SELECT text, 1 - (embedding <=> %s::vector) AS score FROM docs ORDER BY embedding <=> %s::vector LIMIT %s",
            (str(embed(q)), str(embed(q)), k)).fetchall()
    return {"results": [{"text": t, "score": round(s, 3)} for t, s in rows]}

@app.get("/healthz")
def healthz(): return {"status": "ok"}
