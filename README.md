# AI Platform — Semantic Search with pgvector on Kubernetes

A small but complete AI platform service: document ingestion -> embeddings -> **pgvector** similarity
search -> API, deployed on Kubernetes with Helm. This mirrors the pgvector semantic-search work I
run in production, rebuilt as a clean public reference.

## Architecture
```
Docs -> ingest (Python) -> embeddings -> PostgreSQL + pgvector (HNSW index)
                                              |
User query -> API (FastAPI) -> embed query -> cosine similarity search -> top-k results
Deployed: Helm chart -> EKS · CI: GitHub Actions · Observability: /metrics for Prometheus
```

## Why pgvector (not a separate vector DB)
- One datastore to back up, secure and observe — PostgreSQL already holds the source data
- HNSW index gives fast ANN search; exact search available when correctness beats speed
- Transactions keep documents and embeddings consistent — no dual-write drift

## Run locally
```bash
docker compose up -d        # postgres+pgvector, api
curl -X POST localhost:8000/ingest -d '{"text":"Kubernetes pods restart when liveness probes fail"}'
curl "localhost:8000/search?q=why do pods restart"
```

## What this demonstrates
- AI platform engineering: embedding pipelines, vector indexing, retrieval APIs
- Kubernetes delivery: Helm values per environment, probes, resource limits, HPA
- SRE habits: metrics endpoint, structured logs, graceful degradation when the embedder is down

— Purushottam Borase · Senior DevOps / Platform Engineer · github.com/purushottam-borase
