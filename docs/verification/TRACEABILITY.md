# Requirements traceability

Status is evidence-based for the offline implementation. “Partial” means at least one specified aspect remains unverified or unfinished. Test names refer to tests actually present; see the dated verification record for results. The professor's six Slide 8 items are audited separately in `docs/COURSE_COMPLIANCE.md`.

| Requirement | Implementation / artifact | Verification or remaining gap | Status |
|---|---|---|---|
| PROF-01 | `src/evidence.py`, `main.py`, `contracts/charge_sheet_schema.json`, `app.py` | `test_charge_sheet_and_states.py`; independent frontend verification in `docs/qa/QA_REPORT.md` | PASS (offline) |
| PROF-02 | `src/orchestrator.py`, `src/prompt_builder.py` | `test_end_to_end_controls.py` canary/barrier checks | PASS (offline) |
| PROF-03 | `src/schemas.py`, `src/validators.py`, advocate contract | Unit and QA tests check structure; substantive admissions and entailment remain semantic | PARTIAL |
| PROF-04 | `src/schemas.py`, `src/validators.py`, judge contract | Question/format tests; quality of reasons and flip assumption needs review | PARTIAL |
| PROF-05 | Separate judge objects in `RunResult`; `ui/pages/judge_reports.py` | Independent QA reports three-column side-by-side rendering | PASS (offline) |
| PROF-06 | `src/orchestrator.py`, lifecycle fields, frontend judgment display guard | Backend and frontend failure paths tested offline; contradictory failed-judge results are withheld. See `2026-12-19-frontend-fixes.md` | PASS (offline) |
| PROF-07 | Local source and documentation | No deployed app or public repository; user prohibits publishing now | FAIL |
| PROF-08 | `SPECIFICATION.md`, `AGENTS.md`, `docs/audit/` | Local Git initialized, but the read-only `.git` sandbox denied index creation; no commit | PARTIAL |
| PROF-09 | `docs/audit/`, this specification and verification records | Seven stages documented for current iteration; historical details explicitly retrospective | PASS (documentation) |
| PROF-10 | `SPECIFICATION.md`, `app.py`, `ui/pages/` | Independent QA reports input, lifecycle feedback and simultaneous comparison | PASS (offline) |
| ENG-01 | `ChargeSheetInput`, `contracts/charge_sheet_schema.json` | `test_charge_sheet_and_states.py` | PASS |
| ENG-02 | `accept_charge_sheet()` | Invalid inputs and saved result rejected before provider call in `test_charge_sheet_and_states.py` | PASS |
| ENG-03 | `src/evidence.py` | Registry freshness and text comparison tests; provenance checked against original pack | PASS |
| ENG-04 | `src/evidence.py`, `prompts/common.md` | Original fact and selected disallowed-source tests; detection of all unsupported text cannot be proven deterministically | PARTIAL |
| ENG-05 | `src/schemas.py`, `src/validators.py`, generated schemas | Citation tests; classification accuracy is self-reported and semantic | PARTIAL |
| ENG-06 | `Alternative`, `validate()`, JSON Schema constraints, `prompts/evaluator.md` | Four fields and explicit counterfactual/Mill alternative checks tested; omitted or mislabeled alternatives need semantic/human review | PARTIAL |
| ENG-07 | `src/validators.py` | Question and exact coverage marker tests; marker does not demonstrate a substantive admission or answer | PARTIAL |
| ENG-08 | `src/validators.py`, Pydantic | Unit and independent adversarial tests; known narrow-pattern bypasses remain | PASS for listed checks; not a semantic guarantee |
| ENG-09 | `src/evaluator.py`, `src/orchestrator.py`, `prompts/evaluator.md` | Injected offline evaluator tests verify repair, semantic feedback and isolation; frontend wrapper now rejects incompatible settings. No live semantic evaluation or accuracy measurement | PARTIAL |
| ENG-10 | `src/orchestrator.py`, `src/config.py` | Repair, barrier and partial judge tests | PASS (offline) |
| ENG-11 | `RunResult`, manifest checkpoints, orchestration | Running/completed/failed/partial agent states tested; pending initialized and written before running | PASS (backend) |
| ENG-12 | `src/orchestrator.py` | Simulated live-provider failure does not yield mock arguments or judgments | PASS (offline simulation) |
| ENG-13 | Run directories, snapshots, manifest, attempts, reports | `test_charge_sheet_and_states.py` and pipeline tests; automatic resumption is not implemented | PASS for stated local persistence |
| ENG-14 | `src/config.py`, `.gitignore`, `src/llm_client.py` | Secret representation and trusted-host tests; no output-token accounting beyond per-request limit; no security audit | PARTIAL |
| ENG-15 | `src/llm_client.py`, `.env.example` | Offline injection tests; no live call or model compatibility test | PARTIAL |
| ENG-16 | `src/schemas.py`, `src/contract_schemas.py`, `contracts/` | Regeneration drift and standard `jsonschema` validation tests; runtime has additional role and temporal checks | PASS for stated structural generation |
| ENG-17 | `.gitignore`, protected originals, unchanged frontend | Inspect Git index and ignore rules before commit; no public upload | PASS subject to commit inspection |
| ENG-18 | `tests/`, `docs/verification/`, local mock result | Dated verification record and mock artifact; full semantic/live assessment excluded | PASS (offline scope) |
