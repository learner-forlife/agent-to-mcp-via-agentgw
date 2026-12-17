# Evidence: it-mcp blocked

Gateway request log with enforcement on (identifiers removed, trimmed):

```json
{
  "httpRequest": {"requestMethod": "POST", "requestUrl": "https://IT_MCP_HOST/mcp",
                  "status": 403, "userAgent": "google-adk/2.17.0"},
  "jsonPayload": {
    "agentGatewayInfo": {"mcpInfo": {"method": "tools/list"}},
    "authzPolicyInfo": {"result": "DENIED"}
  },
  "resource": {"labels": {"gateway_name": "employee-agent-gw-egress", "location": "us-central1"}},
  "severity": "WARNING"
}
```

In the Playground, "order a laptop" returned: *I cannot do that because it is not available
to the HR assistant.* That sentence comes from the agent's instruction; the log above is the proof.
