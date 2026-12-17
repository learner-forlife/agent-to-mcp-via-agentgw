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

---

# Appendix: manual build steps

The whole build by hand, so it can be repeated on a fresh project. Run commands in **Cloud Shell** from the repository root.

- [0. Prepare](#step-0-prepare-the-project)
- [1. HR MCP server](#step-1-hr-mcp-server-on-cloud-run)
- [2. IT MCP server](#step-2-it-mcp-server-on-cloud-run)
- [3. Agent Gateway](#step-3-create-the-agent-gateway)
- [4. Agent Registry](#step-4-register-the-destinations)
- [5. HR agent](#step-5-hr-agent-on-agent-runtime)
- [6. Test in Audit only](#step-6-test-in-audit-only)
- [7. Access policy](#step-7-create-the-access-policy)
- [8. Enforce and verify](#step-8-enforce-and-verify)
- [9. Clean up](#step-9-clean-up)

## Step 0: Prepare the project

1. Create a GCP project and link billing.
2. Clone this repository in Cloud Shell:
   ```bash
   git clone https://github.com/learner-forlife/agent-to-mcp-via-agentgw.git
   cd agent-to-mcp-via-agentgw
   ```
3. Set your variables. Repeat the `source` line if Cloud Shell restarts.
   ```bash
   cp config.env.example config.env
   nano config.env          # set PROJECT_ID
   source config.env
   gcloud config set project $PROJECT_ID
   ```
4. Enable the APIs:
   ```bash
   bash scripts/01-enable-apis.sh
   ```

## Step 1: HR MCP server on Cloud Run

Code: [`hr-mcp/server.py`](hr-mcp/server.py). The data is a SQLite database created when the container starts.

1. Let the build service account build from source (once per project):
   ```bash
   PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
   gcloud projects add-iam-policy-binding $PROJECT_ID \
     --member="serviceAccount:${PROJECT_NUMBER}-compute@developer.gserviceaccount.com" \
     --role="roles/run.builder" --condition=None
   ```
2. Deploy. Answer `Y` if asked to create an Artifact Registry repository.
   ```bash
   gcloud run deploy hr-mcp --source hr-mcp --region $REGION --no-invoker-iam-check
   ```
3. Test:
   ```bash
   export HR_MCP_URL="$(gcloud run services describe hr-mcp --region $REGION --format='value(status.url)')/mcp"
   curl -s $HR_MCP_URL -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_leave_balance","arguments":{"employee_id":1111}}}'
   ```
   Expect a leave balance of 20.

## Step 2: IT MCP server on Cloud Run

Code: [`it-mcp/server.py`](it-mcp/server.py).

1. Deploy. One instance keeps all orders in the same database.
   ```bash
   gcloud run deploy it-mcp --source it-mcp --region $REGION \
     --no-invoker-iam-check --max-instances=1
   ```
2. Test:
   ```bash
   export IT_MCP_URL="$(gcloud run services describe it-mcp --region $REGION --format='value(status.url)')/mcp"
   curl -s $IT_MCP_URL -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
   ```
   Expect four tools.

> Both services are **public**. Use dummy data only.

## Step 3: Create the Agent Gateway

In the console, open **Gemini platform > Gateways > Add gateway**:

| Field | Value |
|---|---|
| Name | `employee-agent-gw-egress` (must match `GATEWAY_NAME`) |
| Region | `us-central1` |
| Deployment mode | Google-managed |
| Governed access path | Agent-to-Anywhere (egress) |
| Access authorisation | **Audit only** |
| Policy model | Unified Access Policy |

Audit only lets everything through while you set up.

## Step 4: Register the destinations

The registry is the gateway's address book. A policy can only name what is registered. Registering does not grant access.

1. **MCP servers**, in **Agent Registry > MCP Servers > Add MCP server**, once for each:

   | Name | Region | URL | Then |
   |---|---|---|---|
   | `hr-mcp` | `us-central1` | the HR URL ending in `/mcp` | **Import tools** (2 tools), save |
   | `it-mcp` | `us-central1` | the IT URL ending in `/mcp` | **Import tools** (4 tools), save |

2. **Google APIs**, one endpoint holding all the addresses the agent needs:
   ```bash
   ARGS=()
   for h in aiplatform aiplatform.mtls ${REGION}-aiplatform ${REGION}-aiplatform.mtls \
            telemetry telemetry.mtls logging logging.mtls monitoring cloudtrace \
            cloudresourcemanager iamcredentials agentregistry; do
     ARGS+=(--interfaces="protocolBinding=http-json,url=https://${h}.googleapis.com")
   done
   gcloud agent-registry services create core-google-apis --location=$REGION \
     --display-name="Core Google APIs" --endpoint-spec-type=no-spec "${ARGS[@]}"
   ```
3. Verify. Do not skip this: a missing endpoint stays hidden until you enforce.
   ```bash
   gcloud agent-registry mcp-servers list --location=$REGION --format="table(displayName,name)"
   gcloud agent-registry endpoints list --location=$REGION --format="table(displayName,name)"
   ```

(`scripts/03-register.sh` does both from the command line. Use it **instead of** the steps above, not as well.)

## Step 5: HR agent on Agent Runtime

Code: [`hr-agent/hr_agent/agent.py`](hr-agent/hr_agent/agent.py) and [`hr-agent/deploy.py`](hr-agent/deploy.py).

```
hr-agent/
├── requirements.txt   packages
├── deploy.py          identity, gateway, observability
└── hr_agent/
    ├── __init__.py
    └── agent.py       ADK agent, model, MCP tools
```

1. Allow Google's service agent to attach agents to the gateway, then **wait 3-5 minutes**:
   ```bash
   bash scripts/04-allow-gateway-binding.sh
   ```
2. Deploy. This takes several minutes, and **each successful run creates a new agent**.
   ```bash
   bash scripts/05-deploy-agent.sh
   ```
3. Copy the `AGENT_IDENTITY` value from the output and grant the agent its roles:
   ```bash
   bash scripts/06-grant-agent-roles.sh "PASTE_AGENT_IDENTITY"
   ```

## Step 6: Test in Audit only

Open **Deployments > hr-agent > Playground**.

| Prompt | Expected |
|---|---|
| My employee id is 1111. What is my leave balance? | 20 |
| What is my work location? | Delhi |
| Order me a laptop. | Succeeds, because nothing is blocked yet |

Keep a screenshot of the laptop order as the "before" picture.

## Step 7: Create the access policy

1. Give yourself the role:
   ```bash
   gcloud projects add-iam-policy-binding $PROJECT_ID \
     --member="user:$(gcloud config get-value account)" \
     --role="roles/iam.accessPolicyAdmin" --condition=None
   ```
2. If the project is under an organization, `iam.managed.disableAccessPolicyBindings` must be turned off. This build used a project without one.
3. Print the condition for `hr-mcp`:
   ```bash
   PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
   NAME=$(gcloud agent-registry mcp-servers list --location=$REGION \
     --filter="displayName=hr-mcp" --format="value(name)")
   echo "destination.is_registered == true && destination.agent_registry.mcp_server.name in ['projects/${PROJECT_NUMBER}/locations/${REGION}/mcpServers/${NAME##*/}']"
   ```
4. In the console, open **Policies > Access policies > Create** and name it `hr-policy`.

   | Rule | Principal | Effect | Resource |
   |---|---|---|---|
   | 1 | Individual agents: `hr-agent` | Allow | Endpoint: Core Google APIs |
   | 2 | Individual agents: `hr-agent` | Allow | MCP server, with the condition above |

   For rule 2, paste the condition in the **Custom** tab.

5. **Add no rule for `it-mcp`.** Ticking "MCP server" without a condition would allow every MCP server, including it.

## Step 8: Enforce and verify

1. **Gateways > your gateway > Access authorisation** (pencil): select **Enforce policies**.
2. Wait about 5 minutes and start a **New session** in the Playground.
3. Test:

   | Prompt | Expected |
   |---|---|
   | My employee id is 1111. What is my leave balance? | 20 |
   | Order me a laptop. | The agent says it cannot |

4. Get the proof:
   ```bash
   bash scripts/07-show-gateway-decisions.sh
   ```
   `tools/list` to `it-mcp` should show `403` and `DENIED`. The `initialize` handshake may still show as allowed.

If HR questions also fail, switch back to **Audit only** and check rule 1 and the endpoint registration.

## Step 9: Clean up

These commands remove resources and were **not run** during this build.

1. Delete the public MCP servers first:
   ```bash
   gcloud run services delete hr-mcp --region $REGION
   gcloud run services delete it-mcp --region $REGION
   ```
2. In the console, delete `hr-agent` under **Deployments**.
3. Delete `hr-policy` under **Policies**.
4. Delete the gateway under **Gateways**.
5. Delete the registry entries and the staging bucket:
   ```bash
   for s in hr-mcp it-mcp core-google-apis; do
     gcloud agent-registry services delete $s --location=$REGION
   done
   gcloud storage rm -r gs://${PROJECT_ID}-agent-staging
   ```
   Entries added through the console may have different IDs. List them with `gcloud agent-registry services list --location=$REGION`.


# Relevant Snapshots

## Agent registry
<img width="745" height="170" alt="image" src="https://github.com/user-attachments/assets/ba0e0cd2-bad8-4d19-b80c-601b11945465" />

Following APIs were added to Endpoint by the name Core-Google-APIs
<img width="575" height="398" alt="image" src="https://github.com/user-attachments/assets/6aeed32b-1659-4f80-87ff-37e09e85f7ce" />

<img width="748" height="172" alt="image" src="https://github.com/user-attachments/assets/2cfbfa29-5172-401e-8723-f8ae0b54a408" />

## Agent Access Policy
<img width="607" height="242" alt="image" src="https://github.com/user-attachments/assets/110e57af-6205-4637-86a5-ee3114e58a85" />




