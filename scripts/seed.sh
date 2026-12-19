
#!/usr/bin/env bash
# Seed demo documents and run a semantic search. Requires: docker compose up -d
set -euo pipefail
API="${API:-http://localhost:8000}"
for doc in \
  "Kubernetes pods restart when readiness probes fail" \
  "Terraform state locking prevents concurrent applies" \
  "Golden Signals are latency traffic errors and saturation" \
  "ArgoCD syncs Git state to the cluster continuously" \
  "Error budgets decide when to freeze releases for reliability"; do
  curl -s -X POST "$API/ingest" -H 'Content-Type: application/json' \
    -d "{\"text\": \"$doc\"}" > /dev/null
  echo "ingested: $doc"
done
echo
echo "Search: 'how do I stop bad deploys hurting reliability'"
curl -s "$API/search?q=how+do+I+stop+bad+deploys+hurting+reliability&k=3"
echo
