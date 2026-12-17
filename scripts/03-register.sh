#!/usr/bin/env bash
# Registers both MCP servers and the Google APIs in Agent Registry.
set -euo pipefail
for s in hr it; do
  url="$(gcloud run services describe ${s}-mcp --region "$REGION" --format='value(status.url)')/mcp"
  curl -s "$url" -H "Content-Type: application/json" \
    -H "Accept: application/json, text/event-stream" \
    -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | jq '{tools: .result.tools}' > ${s}-toolspec.json
  gcloud agent-registry services create ${s}-mcp --location="$REGION" --display-name="${s}-mcp" \
    --mcp-server-spec-type=tool-spec --mcp-server-spec-content=${s}-toolspec.json \
    --interfaces="protocolBinding=jsonrpc,url=${url}"
done
ARGS=()
for h in aiplatform aiplatform.mtls ${REGION}-aiplatform ${REGION}-aiplatform.mtls \
         telemetry telemetry.mtls logging logging.mtls monitoring cloudtrace \
         cloudresourcemanager iamcredentials agentregistry; do
  ARGS+=(--interfaces="protocolBinding=http-json,url=https://${h}.googleapis.com")
done
gcloud agent-registry services create core-google-apis --location="$REGION" \
  --display-name="Core Google APIs" --endpoint-spec-type=no-spec "${ARGS[@]}"
