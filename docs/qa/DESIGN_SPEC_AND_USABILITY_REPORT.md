# Tribunal AI — Interface Design Specification & Usability Report

**Historical design.** Iteration 10 groups the original functions into The case, Arguments, Judgments, and Evaluation and audit. The [current walkthrough](../USER_GUIDE.md) and [browser record](../verification/ITERATION_10_VERIFICATION.md#browser-and-installation) supersede the navigation and testing instructions below. No independent novice study is claimed.

**Audience:** Course evaluator, project lead, and frontend/backend developers (`SPECIFICATION.md` / Slide 24).  
**Scope:** Session 4 Streamlit frontend (`app.py`, `ui/`) for Case `TRB-JS-001`, evaluated against Slide 8 and Slides 14–24.  
**Target Length:** Concise operational reference (~1,100 words).

---

## Part A — Interface Design Specification (Slide 21 & Slide 22)

### 1. User Flow (Including Error & Failure Paths)
1. **Inspect Case & Stage Input:** User opens the application (`1. Case Overview`) and inspects Case `TRB-JS-001`, agreed facts (`F11–F18`), and the staged charge-sheet input status.
2. **Choose or Submit Charge Sheet (Section 1):**
   - *Path A (Default):* Use `Bundled TRB-JS-001` (pre-validated).
   - *Path B (Uploaded):* Download the template (`charge_sheet_template.json`) or upload a `tribunal_charge_sheet` JSON file. `validate_charge_sheet_input()` runs **before** any execution.
   - *Rejection Path:* If the file is missing, malformed JSON, tampered (`facts`, `charge_sheet`, `case_id`, extra fields), or an uploaded `result.json`, the sidebar displays a red validation error and disables **Run Tribunal** (`disabled=True`).
3. **Configure & Run Tribunal (Section 2):**
   - Select `Backend Mock (Offline)` (default) or `Backend Live (OpenRouter)` (requires explicit confirmation checkbox + optional semantic review toggle).
   - Clicking **Run Tribunal** locks duplicate clicks (`is_running_tribunal`), displays a progress spinner (`st.spinner`), and delegates to `src.orchestrator.run_tribunal(..., charge_sheet=...)`.
   - *Failure Paths (Slide 19):* Exceptions never load `example_run.json` or `mock` results. Failures produce an explicit `FAILED` or `PARTIAL_FAILURE` payload with no default verdicts.
4. **Inspect Independent Outputs:**
   - **Side-by-Side Judgments (`4. Three Independent Judge Reports`):** Judge A (Kant), Judge B (Mill), and Judge C (Arendt) render simultaneously in 3 side-by-side columns with zero voting, averaging, or merged verdict.
   - **Advocates, Evidence, Audits & Exports:** Inspect the 4 isolated advocate submissions (`Page 3`), `F11–F18` citation trace (`Page 2`), validation/semantic matrix (`Page 5`), lifecycle/attempt artifacts (`Page 6`), and downloadable `.md`/`.json`/`.csv` files (`Page 7`).
5. **Inspect Stored Run (`Section 3`, Separate from Charge-Sheet Input):** Users may load a saved `runs/*/result.json`, upload a stored `result.json`, or inspect `contracts/example_run.json`. Submitting a `tribunal_charge_sheet` into the result inspector is explicitly rejected with a redirect hint.

### 2. Information Hierarchy (What User Sees First, Next, Last)
- **Top of Every Screen:**
  1. Active Run Notice (when triggered).
  2. Mode / Lifecycle Banner (`ILLUSTRATIVE SCHEMA EXAMPLE`, `EXECUTION FAILED`, `PARTIAL FAILURE`, `OFFLINE MOCK FIXTURE`, or `LIVE MODEL RUN COMPLETED`).
  3. Page Header Banner (role + purpose).
- **Primary Decision Views (`Page 1` & `Page 4`):**
  - `Page 1`: Pre-run Charge-Sheet Input Badge -> 4 Lifecycle Metrics (`Execution State`, `Run Mode`, `Validated Advocates`, `Independent Judges`) -> Charge-Sheet Record & Open Questions -> Roster Status.
  - `Page 4`: Top failure/partial banner (if any) -> Three simultaneous judge columns (`Verdict Seal`, `Main Principle`, `Factual Reasons`, `Objection & Response`, `Decisive Doubt`) -> Collapsible `Audit & Framework` details last.

### 3. Interaction Model & Norman's Two Gulfs (Slides 16–18)
- **Gulf of Execution ("What the design asks"):**
  - Sidebar numbers the sequence (`1. Charge-Sheet Input` -> `2. Run Tribunal` -> `3. Inspect Stored Run`), making the right action obvious and blocking invalid actions (`Run Tribunal` disabled when charge-sheet upload is invalid; live mode gated behind explicit confirmation).
- **Gulf of Evaluation ("What it shows and admits"):**
  - Every run admits its exact provenance (`mode`, `model`, `execution_state`), per-agent lifecycle (`PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, `SKIPPED`), and semantic status (`UNEVALUATED (not_run)`, `PASSED`, `FAILED`, `ERROR (UNEVALUATED)`).
- **Clarity Without Crowding (Slide 20):** Detailed claim lists, alternative matrices, and raw JSON/attempt files live inside collapsible expanders below primary verdicts and summaries.

### 4. Feedback States (Slow, Failed, Empty, Mock vs Live)
- **Slow / Running:** `st.spinner("Running Tribunal in ... mode...")` + disabled **Run Tribunal** button preventing duplicate concurrent invocations.
- **Empty / Illustrative:** `example_run.json` clearly announces `"No agents were executed in this structural example"` and displays `NO RULING` / `NOT EXECUTED` instead of fake answers.
- **Partial Failure (`PARTIAL_FAILURE`):** Amber top banner + red `FAILED — NO VERDICT` seal in the failed judge's column while surviving judge columns remain fully legible side by side.
- **Total Failure (`FAILED`):** Red top banner (`EXECUTION FAILED`) + `FAILED — NO VERDICT` / `SKIPPED — NO VERDICT` seals in judge columns, retaining error reason without default verdicts or mock substitution.
- **Mock vs Live:** Mock runs display an amber `OFFLINE MOCK FIXTURE` warning in the UI and exported Markdown; Live runs display a green `LIVE MODEL RUN COMPLETED` banner noting the model ID and semantic review caveat.

---

## Part B — Slide 8 & Slides 14–24 Compliance Audit

| Criterion | Status | Implementation Evidence |
|---|---|---|
| **Slide 8 #1:** Charge sheet in agreed format | **PASS** | Separate `1. Charge-Sheet Input` flow + template download + `validate_charge_sheet_input()` pre-run check (`app.py`, `ui/data_service.py`). |
| **Slide 8 #2:** 4 advocates & 3 judges isolated | **PASS** | Enforced by `src/orchestrator.py` and verified in `test_end_to_end_controls.py`. |
| **Slide 8 #3:** Required output formats | **PASS (structural)** | Pydantic + Draft 2020-12 schemas + runtime checks; semantic quality requires `--semantic-review` + human review. |
| **Slide 8 #4:** Three verdicts side by side, never combined | **PASS** | `ui/pages/judge_reports.py` renders `st.columns(3)` simultaneously; zero aggregation/voting anywhere. |
| **Slide 8 #5:** Failed run shown as failure, never verdict | **PASS** | Exception fallback to `example_run.json` removed; live failure never substitutes mock; explicit `FAILED`/`SKIPPED`/`PARTIAL_FAILURE` seals. |
| **Slide 8 #6:** Deployed app & public repo with audit trail | **OPEN (Blocked by Policy)** | Prohibited by user authorization/Git ownership rules during this phase. |
| **Slides 14–24:** Design spec, gulfs, legibility, failure, docs | **PASS** | Implemented across `app.py`, `ui/`, and this document. |

---

## Part C — Usability & Visual Verification Summary

- **Real Streamlit `AppTest` Execution (`tests/integration/test_ui_pages_smoke.py`):** Verified initial load, fresh offline mock execution, all 7 pages, simultaneous 3-column judge rendering (`len(at.tabs) == 0`, all 3 judges & verdicts present), disabled **Run Tribunal** when awaiting charge-sheet upload, and explicit rendering across `FAILED`, `PARTIAL_FAILURE`, and `example_run.json` states.
- **Live Browser Verification (`http://localhost:8501` at `1280x800`, `768x900`, `430x932`):**
  - Contrast verified across Navy Blue / Ivory / Muted Gold palette (hero banners, alerts, metrics, tabs, radio controls, download buttons, sidebar selectboxes, light-mode HTML tables, and mobile drawer collapse).
  - Zero console errors and zero Streamlit deprecation warnings (`width="stretch"`).
- **Remaining Minor Usability Note:** On narrow `1280px` desktop widths with the sidebar open, 3 side-by-side judge columns naturally wrap multi-line text vertically, and `INCOMPLETE` in 4-column `st.metric` sits snug within its border (`0.84rem`). Both remain legible and overflow-free.
