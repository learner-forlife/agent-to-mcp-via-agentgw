import os

import agentplatform
from agentplatform import types
from agentplatform.frameworks import AdkApp

from hr_agent.agent import root_agent

PROJECT_ID = os.environ["PROJECT_ID"]
REGION = os.environ["REGION"]
GATEWAY = f"projects/{PROJECT_ID}/locations/{REGION}/agentGateways/{os.environ['GATEWAY_NAME']}"

client = agentplatform.Client(project=PROJECT_ID, location=REGION,
                              http_options=dict(api_version="v1beta1"))

remote = client.runtimes.create(
    agent=AdkApp(agent=root_agent),
    config={
        "display_name": "hr-agent",
        "identity_type": types.IdentityType.AGENT_IDENTITY,
        "agent_gateway_config": {"agent_to_anywhere_config": {"agent_gateway": GATEWAY}},
        "staging_bucket": f"gs://{PROJECT_ID}-agent-staging",
        "requirements": "requirements.txt",
        "extra_packages": ["hr_agent"],
        "env_vars": {
            "HR_MCP_URL": os.environ["HR_MCP_URL"],
            "IT_MCP_URL": os.environ["IT_MCP_URL"],
            "GOOGLE_API_PREVENT_AGENT_TOKEN_SHARING_FOR_GCP_SERVICES": "False",
            "GOOGLE_CLOUD_AGENT_ENGINE_ENABLE_TELEMETRY": "true",
            "OTEL_SEMCONV_STABILITY_OPT_IN": "gen_ai_latest_experimental",
            "OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT": "EVENT_ONLY",
        },
    },
)

print("RESOURCE:", remote.api_resource.name)
print("AGENT_IDENTITY:", remote.api_resource.spec.effective_identity)
