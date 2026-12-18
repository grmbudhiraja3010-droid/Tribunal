# Architecture and handoff

`charge_sheet` JSON or the bundled case → strict case and fact comparison → per-run evidence snapshot → four isolated advocate calls → deterministic validation and up to two repairs → barrier → three isolated judge calls on the same four accepted submissions → separate result records and audit artifacts.

`src/evidence.py` owns input validation and registry construction; `src/prompt_builder.py` supplies isolated inputs; `src/orchestrator.py` owns lifecycle and barrier; `src/validators.py` and optional `src/evaluator.py` check submissions; `src/llm_client.py` owns live calls. `src/mock.py` is a labeled offline fixture provider. `src/schemas.py` and `src/contract_schemas.py` define and generate contracts. `app.py` and `ui/` are frontend-owned and were not changed for this update.

Frontend handoff: add a distinct charge-sheet JSON upload using `contracts/charge_sheet_schema.json`, show validation before a run, pass the parsed input or a safe local path as `charge_sheet=`, show `execution_state` and each `agent_states` entry, and display the three separate judgments simultaneously without aggregation. Keep saved result uploads distinct. Display errors and incomplete states without fallback verdicts. `contracts/API_CONTRACT.md` defines compatibility with existing lowercase status fields.

The backend stores local files; it does not provide a database, automatic checkpoint resumption, multi-user access, deployment configuration, public hosting, or a live-tested model integration.
