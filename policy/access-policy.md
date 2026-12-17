# Access policy: hr-policy

Created in the console: **Gemini platform > Policies > Access policies > Create**.

| Rule | Principal | Effect | Resource |
|---|---|---|---|
| 1 | hr-agent | Allow | Endpoint: Core Google APIs |
| 2 | hr-agent | Allow | MCP server: hr-mcp |
| none | | | it-mcp has no rule, so it is denied |

## Condition for rule 2

The console has no MCP server picker, so the server is named in an expression.
Use the **Custom** tab, or a **Name equals** condition:

    destination.is_registered == true && destination.agent_registry.mcp_server.name in ['projects/PROJECT_NUMBER/locations/REGION/mcpServers/HR_MCP_REGISTRY_ID']

Get the registry ID:

    gcloud agent-registry mcp-servers list --location=REGION --format="table(displayName,name)"

**Warning:** ticking "MCP server" with no condition allows every MCP server.
