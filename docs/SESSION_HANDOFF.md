# Tribunal session handoff — 19 December 2026

This is the end-of-session snapshot for `E:\Tribunal\Tribunal`. No live API request, commit, push, or deletion was made while preparing it. The latest implementation verification was completed earlier in this session; tests were not rerun solely to write this handoff.

## Current status

The local application supports the single course case TRB-JS-001. Its offline mock pipeline and Streamlit frontend work together. Four advocates run independently against the same accepted charge sheet. Three judges receive the same four validated arguments and run independently; their judgments stay separate and the user retains the final decision. There is no voting or merged verdict.

The course Definition of Done is **not complete**: live model behavior and evaluator quality have not been verified, the app has not been verified as deployed, and there is no local commit or confirmed public repository. Semantic validation is fallible, and a valid citation ID or copied admission marker does not prove factual support or a substantive admission. Mock outputs are handwritten test fixtures, not real model judgments.

## Completed work

Backend: Python `asyncio` orchestration; an OpenRouter adapter using the OpenAI-compatible SDK; environment-configured models; Pydantic outputs and generated JSON Schemas; seven isolated role contexts; case input validation before provider calls; a case-specific registry preserving F11–F18; deterministic checks and an optional isolated semantic evaluator; up to two role-content corrections; separate bounded evaluator-output corrections; global API-attempt and concurrency controls; explicit run/agent states; local snapshots, manifests, attempt records and reports. A failed advocate blocks the judges; a failed judge is not assigned a default verdict, and successful independent judgments can be retained.

Frontend: charge-sheet input and validation; offline mock execution and explicitly confirmed live-mode selection; seven navigation pages; separate side-by-side judgments; validation, execution and download views; explicit failure and partial-failure displays; failed or unvalidated judge output withheld from views and exports; inspected result files labeled unverified; malformed result-shape handling; and rejection of mock mode with semantic review. The existing visual theme and layout were retained. The raw local audit artifacts are not modified when failed outputs are hidden in the UI.

See `SPECIFICATION.md`, `contracts/API_CONTRACT.md`, `docs/COURSE_COMPLIANCE.md`, `docs/verification/TRACEABILITY.md` and `docs/verification/2026-12-19-frontend-fixes.md` for details and limitations. The earlier `docs/verification/2026-12-19-frontend-review.md` and QA-remediation report record historical failures; the subsequent frontend-fixes report supersedes those earlier frontend findings and test counts. Some historical text in `docs/COURSE_COMPLIANCE.md` still describes the formerly obsolete tests before they were updated; use the newer verification record for current results.

## Latest test results

The most recent full offline run returned **91 passed, 1 skipped, 22 subtests passed**:

```powershell
.\.venv\Scripts\python.exe -m pytest -q --tb=short
```

The skip is the backend-unavailable frontend fallback test; the backend was available. An earlier full-suite repetition had an intermittent mock-run failure caused by a Windows `PermissionError` during manifest replacement; a later complete run passed. In a separate 12-run AppTest check, two mock runs reported the same error. The cause has not been established. See `docs/verification/2026-12-19-frontend-fixes.md`.

The latest recorded mock pipeline completed with four advocate submissions and three separate judgments. To reproduce an offline run:

```powershell
.\.venv\Scripts\python.exe main.py --mode mock
```

For an explicit charge-sheet input test, generate a template in a private location and submit it:

```powershell
.\.venv\Scripts\python.exe main.py --write-charge-sheet-template "$env:TEMP\tribunal-charge-sheet.json"
.\.venv\Scripts\python.exe main.py --mode mock --charge-sheet "$env:TEMP\tribunal-charge-sheet.json"
```

The template contains restricted case material; do not publish it. Results and audit files are written under `runs/`, which is ignored by Git.

## Known unresolved issues

1. **Windows manifest replacement:** `manifest.json.tmp` → `manifest.json` has intermittently failed with `PermissionError` during mock execution. It occurred during one full test run and twice in the 12-run AppTest check. Do not assume the cause or hide the failure; reproduce and investigate the Windows file-replacement behavior. The backend checkpoint code was not changed during the frontend-only fix.
2. **Semantic fidelity:** deterministic checks cover schemas, evidence IDs, selected patterns and explicit structured rules; they cannot prove a claim is entailed by a cited fact, a copied admission marker is substantively addressed, or every paraphrase and omitted counterfactual is detected. Optional LLM review is also fallible. Human review is still required.
3. **Live behavior:** no live OpenRouter execution, real evaluator-quality check, model compatibility test or paid-request cost measurement has been performed. There is no basis yet for declaring live output reliable.
4. **Private assets and portability:** `.gitignore` excludes the `assets/` and `Data/` directories, including material needed at runtime. A temporary source export failed without the case files and succeeded in mock mode after authorized local assets were supplied. A fresh clone alone is not self-contained. See `docs/architecture/ASSET_DISTRIBUTION.md`.
5. **Result provenance:** uploaded and saved JSON is labeled unverified; shape checks and a run ID are not cryptographic proof that a live run occurred. Checkpoint files are local audit records, not an automatic resume or multi-user persistence system.
6. **Publication and deployment:** no deployment or public repository has been verified. Course materials, credentials and private run artifacts must not be published without the relevant permission and review.

## Local assets and environment

Keep these files available locally, with their original contents protected:

- `assets/original_asset_pack.md`, `assets/charge_sheet.md` and `assets/agreed_facts.json`.
- `assets/advocates/jon_snow.md`, `tyrion.md`, `daenerys.md` and `grey_worm.md`.
- `assets/judges/kant.md`, `mill.md` and `arendt.md`.
- The Session 4 presentation is in `Data/Initial_files/` and is restricted course material. `assets/verified_tv_evidence.json` is currently empty and is not an active evidence source.

The existing `.env` is local and ignored. Do not print, copy into documentation, commit or share its values. The variable names are:

| Variable | Purpose |
|---|---|
| `OPENROUTER_API_KEY` | Required for live OpenRouter calls. |
| `OPENROUTER_MODEL` | Required live model ID. |
| `OPENROUTER_EVALUATOR_MODEL` | Required when live semantic review is enabled. |
| `OPENROUTER_BASE_URL` | OpenRouter HTTPS endpoint; the example is `https://openrouter.ai/api/v1`. |
| `MAX_CONCURRENCY` | Concurrent request limit; example default `4`. |
| `MAX_REPAIRS` | Content correction limit per role; example default `2`, maximum `2`. |
| `REQUEST_TIMEOUT_SECONDS` | Timeout; example default `90`. |
| `MAX_API_ATTEMPTS` | Shared API request-attempt budget per run; example default `50`. |
| `MAX_OUTPUT_TOKENS` | Maximum output tokens per request; example default `4000`. |
| `RUNS_DIR` | Local run-artifact directory; example default `runs`. |

Values above are **example defaults**, not a statement of the private `.env` contents. If `.env` is missing in another authorized local setup, create it only if absent with `if (-not (Test-Path .env)) { Copy-Item .env.example .env }`, then configure it privately. Never overwrite the existing `.env` just to copy the example.

## Start and offline commands

In PowerShell, from the project root:

```powershell
Set-Location E:\Tribunal\Tribunal
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```

To run the suite or mock pipeline without relying on shell activation:

```powershell
Set-Location E:\Tribunal\Tribunal
.\.venv\Scripts\python.exe -m pytest -q --tb=short
.\.venv\Scripts\python.exe main.py --mode mock
```

If dependencies must be installed later, use only the existing virtual environment:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-ui.txt
.\.venv\Scripts\python.exe -m pip check
```

The UI defaults to offline mock mode. Live mode and its confirmation are separate; do not initiate a live execution until the user explicitly authorizes it.

## Pending live verification and budget

For one ideal first-pass run, estimate **7 provider requests** without semantic review, or **14** with one semantic review per role. This assumes every initial output and every evaluator response succeeds, with no transport retries. Repairs, evaluator-output corrections and transport retries increase that count. The example `MAX_API_ATTEMPTS=50` is a shared cap on actual provider request attempts, including evaluator calls and transport retries; hitting it can leave the run incomplete. `MAX_OUTPUT_TOKENS` is a per-request output limit, not a total token or cost cap.

Actual availability, structured-output compatibility, latency, token usage, cost, and semantic quality are unknown until an explicitly authorized live check. Provider pricing and input token counts have not been verified, so no monetary estimate is claimed. Review the configured models and spending limits privately before authorizing one controlled run; inspect each output and its citations afterward rather than treating evaluator approval as proof.

## Recommended next steps

1. Reproduce and fix the intermittent Windows manifest replacement failure; add a deterministic regression and rerun the complete offline suite. Preserve failed-run visibility and do not fabricate success.
2. Have Antigravity review the frontend handoff and tests in `docs/verification/2026-12-19-frontend-fixes.md`, including unverified imports and failed-judge suppression.
3. Resolve the restricted-asset distribution plan with the instructor before attempting a public repository. Keep the original asset pack, presentation, `.env` and runs private unless explicitly authorized.
4. After explicit user authorization, verify one budgeted live run and the separately configured semantic evaluator; manually review the seven outputs, evidence references, temporal scope and role admissions. Keep the three judgments separate.
5. Review the full staged file list for secrets and course material, then create the first local commit and address deployment/publication only when separately authorized.

## Ownership and Antigravity handoff

Antigravity owns `app.py`, `ui/`, `tests/integration/`, `tests/adversarial/` and `docs/qa/`, unless the user explicitly authorizes another contributor to edit them. The user most recently authorized targeted frontend and QA changes. Recently changed frontend files are `app.py`, `ui/data_service.py`, `ui/pages/case_overview.py`, `ui/pages/judge_reports.py`, `ui/pages/execution_logs.py` and `ui/pages/download_reports.py`; relevant QA updates are in `tests/integration/test_backend_contract_integration.py`, `tests/integration/test_ui_pages_smoke.py`, `tests/adversarial/test_backend_validators_adversarial.py` and `tests/adversarial/test_ui_resilience.py`. See the frontend-fixes verification report for the exact coordination notes. Other backend work is under `src/`, `prompts/`, `contracts/`, `tests/unit/`, `main.py` and engineering docs.

## Git and ignore status at handoff

- Current branch: `main`; **no commits yet**.
- Remote: `origin` → `https://github.com/grmbudhiraja3010-droid/Tribunal.git` for fetch and push. Its remote contents and publication status were not checked over the network.
- `git status --short --branch` reports the project files as untracked (`??`): `.env.example`, `.gitignore`, `AGENTS.md`, `SPECIFICATION.md`, `app.py`, `contracts/`, `docs/`, `main.py`, `prompts/`, requirements files, `src/`, `tests/` and `ui/`. There are no existing commits to compare against and no staged changes were reported. This handoff file is also untracked.
- Earlier in the session, staging failed because the environment denied creation of `.git/index.lock`; no commit was made. No staging, commit or push was attempted while writing this handoff.
- `.gitignore` was reviewed and `git check-ignore` confirmed `.env`, `.venv/`, `runs/`, `assets/original_asset_pack.md`, `assets/agreed_facts.json` and the presentation under `Data/` are ignored. `.env.example` is explicitly allowed. Rules also cover common private-key extensions, `credentials.json`, logs, JSONL files, caches and local agent/config directories. Ignore rules are not a secret scanner: review any future staged content and other credential or backup filenames before committing.

## Shutdown checklist

- [ ] Save any open editor changes and keep this handoff with the project.
- [ ] If a local Streamlit process is running in your terminal, stop it with `Ctrl+C`; this handoff did not start or stop one.
- [ ] Keep `.env`, `.venv/`, `runs/`, `assets/` and `Data/` private and intact.
- [ ] Do not run live mode, commit, push or publish until the appropriate explicit authorization is given.
- [ ] Resume with the manifest failure investigation and full offline tests.
