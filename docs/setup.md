# Setup, in order

Run in Cloud Shell from the repository root, after `source config.env`.

1. `scripts/01-enable-apis.sh` enables the APIs.
2. `scripts/02-deploy-mcp.sh` deploys both MCP servers to Cloud Run.
3. **Console: Gateways > Add gateway.**
   - Name: the value of `GATEWAY_NAME`; region: `us-central1`; Google-managed
   - Path: Agent-to-Anywhere (egress)
   - Access authorisation: **Audit only**; policy model: **Unified Access Policy**
4. `scripts/03-register.sh` registers `hr-mcp`, `it-mcp` and the Google APIs.
5. `scripts/04-allow-gateway-binding.sh`, then wait 3-5 minutes.
6. `scripts/05-deploy-agent.sh` deploys the agent. Note the `AGENT_IDENTITY` line.
7. `scripts/06-grant-agent-roles.sh <AGENT_IDENTITY>`
8. **Test in Audit only** (Deployments > hr-agent > Playground). HR and IT requests both work.
9. **Create the access policy:** see [../policy/access-policy.md](../policy/access-policy.md).
   You need `roles/iam.accessPolicyAdmin`. Projects under an organization must also turn off
   `iam.managed.disableAccessPolicyBindings`.
10. **Switch the gateway to Enforce policies**, wait about 5 minutes, start a new session.
11. `scripts/07-show-gateway-decisions.sh` shows the decisions.
