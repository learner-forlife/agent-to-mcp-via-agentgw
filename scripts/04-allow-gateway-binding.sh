#!/usr/bin/env bash
# Lets the Agent Platform service agent attach agents to the gateway.
set -euo pipefail
gcloud beta services identity create --service=aiplatform.googleapis.com --project="$PROJECT_ID"
gcloud iam roles create agentGatewayBinder --project="$PROJECT_ID" --title="Agent Gateway Binder" \
  --permissions=networkservices.agentGateways.get,networkservices.agentGateways.use,networkservices.operations.get
NUM=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:service-${NUM}@gcp-sa-aiplatform.iam.gserviceaccount.com" \
  --role="projects/${PROJECT_ID}/roles/agentGatewayBinder" --condition=None
echo "Wait 3-5 minutes before deploying the agent."
