# Agent governance with Google Cloud Agent Gateway

An HR agent can use HR tools but is blocked from IT tools by policy at the gateway.

```mermaid
flowchart LR
  U[Employee] --> A[hr-agent<br/>ADK on Agent Runtime<br/>Agent Identity]
  A --> G{Agent Gateway<br/>egress}
  G -->|allow| H[hr-mcp<br/>Cloud Run]
  G -.->|deny 403| I[it-mcp<br/>Cloud Run]
  G -->|allow| M[Google APIs<br/>Gemini, logging, tracing]
```

| Component | Detail |
|---|---|
| Agent | ADK, `gemini-3.1-flash-lite`, Agent Identity (SPIFFE), telemetry on |
| hr-mcp | `get_leave_balance`, `get_work_location` |
| it-mcp | `get_laptop_count`, `get_monitor_count`, `order_laptop`, `order_monitor` |
| Control | Unified Access Policy evaluated by IAP at the gateway |

## Result
With enforcement on, the agent's `tools/list` call to `it-mcp` was denied with **403**.
See [docs/evidence.md](docs/evidence.md).

## Repository
- `hr-mcp/`, `it-mcp/`: MCP servers
- `hr-agent/`: agent and deployment script
- `scripts/`: setup commands, numbered in order
- `policy/`: access policy rules
- `docs/`: [setup](docs/setup.md), [troubleshooting](docs/troubleshooting.md), [evidence](docs/evidence.md)

## Demo limits
- MCP servers are public and unauthenticated; the data is dummy data.
- Tools trust any `employee_id` given. Real use needs the signed-in user's identity.
- The gateway governs this agent's traffic, not direct calls to the servers.
- The model choice is set in code, not enforced by policy.
- The scripts were assembled from the commands used in the build and have not been run end to end.
