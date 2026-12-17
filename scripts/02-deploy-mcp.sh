#!/usr/bin/env bash
# Demo only: the services are deployed PUBLIC, with dummy data.
set -euo pipefail
cd "$(dirname "$0")/.."
NUM=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${NUM}-compute@developer.gserviceaccount.com" \
  --role="roles/run.builder" --condition=None >/dev/null
gcloud run deploy hr-mcp --source hr-mcp --region "$REGION" --no-invoker-iam-check
gcloud run deploy it-mcp --source it-mcp --region "$REGION" --no-invoker-iam-check --max-instances=1
