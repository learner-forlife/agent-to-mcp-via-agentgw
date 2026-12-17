#!/usr/bin/env bash
set -euo pipefail
gcloud logging read 'resource.type="networkservices.googleapis.com/Gateway" AND jsonPayload.agentGatewayInfo.mcpInfo.method:*' \
  --project="$PROJECT_ID" --freshness=1h --limit=30 \
  --format="table(timestamp.date('%H:%M:%S'), httpRequest.status, jsonPayload.authzPolicyInfo.result, jsonPayload.agentGatewayInfo.mcpInfo.method, httpRequest.requestUrl)"
