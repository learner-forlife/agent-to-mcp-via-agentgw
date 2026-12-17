#!/usr/bin/env bash
# Each successful run creates a NEW agent.
set -euo pipefail
cd "$(dirname "$0")/../hr-agent"
export HR_MCP_URL="$(gcloud run services describe hr-mcp --region "$REGION" --format='value(status.url)')/mcp"
export IT_MCP_URL="$(gcloud run services describe it-mcp --region "$REGION" --format='value(status.url)')/mcp"
gcloud storage buckets describe "gs://${PROJECT_ID}-agent-staging" >/dev/null 2>&1 \
  || gcloud storage buckets create "gs://${PROJECT_ID}-agent-staging" --location="$REGION"
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 deploy.py
