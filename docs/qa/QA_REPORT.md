# Tribunal AI — Independent Quality Assurance Report

**Case Scope:** `TRB-JS-001` (Jon Snow / Daenerys Targaryen Tribunal)  
**Assessment Type:** Session 4 Full-Stack Verification (Frontend, Updated Backend Contracts, Requirements 1–44, Adversarial Suite, Streamlit `AppTest`, and Live Browser Verification)  
**Environment:** Windows · `.venv` Python `3.13.7` · Streamlit `1.65.0` · Pydantic `2.13.4` · Pytest `9.1.1` (Offline Mode — Zero Live API Calls)

---

## 1. Executive Summary

Following Codex's Session 4 backend update (`ChargeSheetInput`, `accept_charge_sheet`, `execution_state`, `agent_states`, and tightened Draft 2020-12 JSON schemas) and the Session 4 frontend upgrade (`app.py`, `ui/`), an independent full-stack verification was executed:

- **Automated Test Suite (`pytest -v`):** **`69 passed, 1 skipped, 9 subtests passed`** (`test_frontend_graceful_fallback_when_backend_unavailable` skipped because backend `src.orchestrator` is implemented).
- **Actual Streamlit Runtime Verification (`streamlit.testing.v1.AppTest`):** Verified `app.py` initialization, fresh offline mock execution, all 7 pages, simultaneous 3-column judge rendering (`Page 4`), disabled `Run Tribunal` guard on missing/invalid charge-sheet uploads, `FAILED` and `PARTIAL_FAILURE` states, and `example_run.json` inspection mode.
- **Live Browser Verification (`http://localhost:8501`):** Verified at `1280x800`, `768x900`, and `430x932` with zero console errors and zero Streamlit deprecation warnings (`width="stretch"`).
- **Security & Cost Controls:** Zero live OpenRouter API calls executed; `.env` secrets are never logged or displayed (`_sanitize_error_message` redacts bearer/API key patterns); live mode requires explicit UI confirmation and an execution lock (`is_running_tribunal`).

---

## 2. Retest of All Previously Identified QA Defects

| ID | Original Finding | Session 4 Retest Result | Verification Evidence |
|---|---|---|---|
| **QA-DEF-001** | Backend & dependencies missing in `.venv` | **RESOLVED** | Full backend + `.venv` packages installed and integrated (`69 passed` in `pytest`). |
| **QA-DEF-002** | Raw JSON schemas permit arbitrary `evidence_ids` | **RESOLVED** | `contracts/advocate_schema.json`, `judge_schema.json` (Draft 2020-12 `allOf`), and `src/validators.py` reject `F99`; verified by `ContractSchemaTests` and `test_backend_rejects_core_adversarial_vectors`. |
| **QA-DEF-003** | `advocate_schema.json` omits 120-word `closing` limit (Req 5) | **RESOLVED** | `contracts/advocate_schema.json` and `src/schemas.py` reject `> 120` words (`ContractSchemaTests`). |
| **QA-DEF-004** | JSON schemas allow empty `evidence_ids` on `audit.claims` | **RESOLVED** | `contracts/advocate_schema.json`, `judge_schema.json`, and `src/validators.py` reject empty `evidence_ids` on `FACT`/`INFERENCE`/`PREDICTION`/`COUNTERFACTUAL`. |
| **QA-DEF-005** | Judge questions `30–44` & `admissions_addressed` omitted | **PARTIALLY RESOLVED** | `contracts/judge_schema.json` and `src/validators.py` enforce `Q30–34`/`Q35–39`/`Q40–44`, 4 `argument_references`, and `Must admit` marker text. Prose substance still requires `--semantic-review` (`MAJ-002`). |
| **QA-DEF-006** | `position` single-sentence constraint (Req 1) omitted in schema | **COMPENSATED BY BACKEND VALIDATOR** | `src/validators.py` enforces 1 sentence (`position_length`). |
| **QA-DEF-007** | `semantic_status="not_run"` epistemic risk | **MITIGATED IN BACKEND & UI** | Backend marks unreviewed runs `not_run` and rejects evaluator errors (`error`); UI renders explicit `UNEVALUATED (not_run)` badges and warnings and never displays `not_run` as passed. |
| **Session 4 UI Gaps** | Missing charge-sheet input, tabbed judges, exception fallback to `example_run.json`, missing `execution_state`/`agent_states` | **RESOLVED** | Dedicated `1. Charge-Sheet Input` + `accept_charge_sheet` pre-validation (`app.py`, `ui/data_service.py`), 3-column side-by-side judges (`ui/pages/judge_reports.py`), fail-closed `FAILED` payloads with zero fallback to `example_run.json` or `mock`, and full `execution_state`/`agent_states` display. |

---

## 3. Remaining Issues (Classified)

### Critical Issues
- **None.** All frontend and Session 4 Slide 8 functional blockers (`PROF-01`–`PROF-06`, `ENG-01`–`ENG-12`) are resolved offline. (Deployment/public repository `PROF-07`/`PROF-08` remains out of scope for local verification and awaits user authorization / Codex Git commit.)

### Major Issues
1. **MAJ-001 · Malformed JSON / Exception Aborts Role Without Using Repair Retries (`src/orchestrator.py` lines 70–91 & `src/llm_client.py` line 27)**
   - **Description:** `OpenRouterProvider.generate()` parses `json.loads(response.choices[0].message.content)` outside its network-retry `except` clause, and `run_tribunal`'s `run_role()` catches any `Exception` and breaks immediately on Attempt 1 without attempting bounded repairs (`max_repairs=2`).
   - **Evidence:** `test_backend_orchestrator_aborts_retry_immediately_on_exception` confirms a single malformed-JSON `ValueError` on Attempt 1 halts `jon_snow` at `attempts=1` and skips all judges.
2. **MAJ-002 · Structural Regex & Marker-Only Bypasses Require `--semantic-review` (`src/validators.py` lines 24–47, 65, 78–81)**
   - **Description:** When `semantic_review=False`, paraphrased hindsight (`"Sansa became Queen in the North and Bran the Broken ruled Westeros"`), verbatim `Must admit` marker copying without prose concessions, large numeric civilian headcounts in Mill (`"500000 civilians"`), and empty `audit.alternatives: []` pass deterministic `validate()`.
   - **Evidence:** Verified directly against `src.validators.validate` in `test_backend_validator_structural_bypass_gaps_documented`.
3. **MAJ-003 · `Settings(mode="mock", semantic_review=True)` Constructor Contradiction (`src/config.py` lines 25, 45 & `src/mock.py` line 19)**
   - **Description:** `Settings.from_env(mode="mock", semantic_review=True)` raises `ValueError`, whereas calling `Settings(mode="mock", semantic_review=True)` directly succeeds and errors in `MockProvider` (`semantic_status="error"`). Mitigated in the frontend (`app.py` restricts semantic review toggle to Live mode; `ui/data_service.py` enforces `False` in mock mode).

### Minor Issues
1. **MIN-001 · `RunResult.status` Never Emits `"failed"` (`src/orchestrator.py` line 110):** Legacy `status` maps both `FAILED` and `PARTIAL_FAILURE` to `'incomplete'` (documented in `contracts/API_CONTRACT.md`), while `execution_state` reports `'FAILED'` vs `'PARTIAL_FAILURE'` accurately.
2. **MIN-002 · Side-by-Side Column & Metric Width on Narrow Desktop (`ui/pages/judge_reports.py`, `ui/pages/case_overview.py`):** At `1280px` with sidebar open, 3 simultaneous judge columns wrap longer paragraphs vertically and 4-column `st.metric` cards fit `INCOMPLETE` tightly at `0.84rem`. Both remain legible and overflow-free.
3. **MIN-003 · Live `.env` Prerequisite:** Live mode requires valid `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, and `OPENROUTER_EVALUATOR_MODEL` (for semantic review).
4. **MIN-004 · Windows `.pytest_cache` Permission Warning:** Pytest emits `PytestCacheWarning` (`WinError 5` on `.pytest_cache/v/cache`), which does not affect test execution.

---

## 4. Readiness Verdict for One Controlled Live Execution

**Verdict: READY (Conditional Go for ONE controlled live execution)**

All frontend Session 4 requirements (Slide 8 #1–#5 and Slides 14–24) and backend isolation/validation controls are verified offline (`69 passed, 1 skipped, 9 subtests passed` in `pytest`, real Streamlit `AppTest` verified, live browser verified). Proceed with **one controlled live execution** under these three conditions:
1. **Enable `--semantic-review`** (or check **Enable Semantic Review (Evaluator Model)** in the UI) to catch `MAJ-002` semantic bypasses.
2. **Confirm `.env` credentials & model IDs** (`OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, `OPENROUTER_EVALUATOR_MODEL`) are valid; default `max_api_attempts=50` bounds quota usage.
3. **Accept `MAJ-001` single-attempt exception behavior:** Any malformed JSON or transient evaluator exception stops that role cleanly without fabricating mock results or default verdicts.
