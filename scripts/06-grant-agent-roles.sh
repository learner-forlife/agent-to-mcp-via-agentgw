#!/usr/bin/env bash
# Usage: ./06-grant-agent-roles.sh <AGENT_IDENTITY printed by deploy.py>
set -euo pipefail
ID=${1:?pass the agent identity}; ID=${ID#principal://}; ID=${ID#spiffe://}
for role in aiplatform.user serviceusage.serviceUsageConsumer logging.logWriter \
            monitoring.metricWriter cloudtrace.agent; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="principal://${ID}" --role="roles/$role" --condition=None >/dev/null
done
