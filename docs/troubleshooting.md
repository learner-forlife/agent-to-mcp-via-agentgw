# Problems met and lessons

| Symptom | Cause and fix |
|---|---|
| Deploy fails: `Permission denied to get Agent Gateway` | The Agent Platform service agent lacked gateway permissions. Run script 04. |
| Policy form finds no "Core Google APIs" | The endpoint was not registered. Audit only had hidden this. Run script 03. |
| `requirements are missing: cloudpickle, pydantic` | Warning only. Add both to requirements.txt. |
| Org policy command: permission denied | This project has no organization; the policy was created without that step. |
| Audit only shows `granted=true` for it-mcp | Do not use this as the test. Check enforced gateway request logs. |
| `initialize` allowed to it-mcp while enforcing | It is only the handshake. Check `tools/list`, which was denied with 403. |
| Gemini 3.1 Flash-Lite not served in us-central1 | The agent calls the model on the `global` location. |
