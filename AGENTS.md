# Tribunal · OpenCode working context

Help the student assess TRB-JS-001 through four independent advocates and three independent judges. Never vote, merge rulings, predetermine a live outcome or decide for the student. OpenCode is the primary agent going forward. Credit the earlier implementation to Codex and Antigravity; preserve historical reports and their uncertainties.

**Owner update, 28 December 2026:** one repository, one deployed app, two versions. V1 assigns the same LLM to seven participants; V2 assigns seven distinct LLMs. Only routing changes. Preserve identical case, prompts, checks, optional reviewer, repair limits and workflow. Final due **29 December 2026, 23:55 IST**. Consult private Sessions 1–9 and notes as guidance; [Iteration 06](docs/iterations/06-agent-reliability.md) records sources and verification. Keep slides out of Git.

**[Iteration 14](docs/iterations/14-protected-live-execution.md) · owner update pending.** Plan `fee209a` extends the existing Render service with two privately provisioned previous AI panels and optional instructor live execution. This owner decision supersedes the Iteration 12 launcher restriction described in the specification. The feature is disabled by default; require separate processing and spending authorization, a verified shared-key ceiling and one explicit instructor confirmation per start. No real provider calls in this iteration. Preserve original runs and keep snapshot files private. See [deployment](docs/DEPLOYMENT.md).

## Before each development-agent run

1. **A real pre-run Git commit is mandatory.** The owner records the starting state and iteration plan before the agent runs. Check the plan, authorized scope, current revision and outstanding edits using permitted read-only inspection. If the committed plan/baseline is missing or cannot be confirmed, stop and flag it. Never create a retroactive record. This rule grants no Git write, push or publication permission.
2. Read [specification](SPECIFICATION.md), [handoff](docs/SESSION_HANDOFF.md), [audit index](docs/audit/AUDIT_INDEX.md), [traceability](docs/verification/TRACEABILITY.md), current iteration plan and [API contract](contracts/API_CONTRACT.md). Consult the authorized original pack before case changes. The [rubric](docs/verification/SEMANTIC_RUBRIC.md) defines substantive review.
3. Respect ownership. Backend scope: `src/`, `main.py`, `prompts/`, `contracts/`, derived backend assets, `tests/unit/`, backend requirements and engineering docs. Antigravity owns `app.py`, `ui/`, `tests/integration/`, `tests/adversarial/` and `docs/qa/`; require explicit authorization to edit. Preserve original assets and slides. Never weaken tests.
4. **Convert frequently reread reference files to compact Markdown once.** Preserve source names, slide/page numbers and speaker notes. Keep private conversions in ignored `Data/reference-md/`; start with `index.md`, search headings and read only relevant sections to minimize token use. Refresh changed sources by hash (`.\.venv\Scripts\python.exe -B Data\reference-md\refresh.py`). Reuse existing Markdown. Check originals for diagrams, extraction gaps, exact wording and case changes. Originals remain authoritative. Never convert credentials or replace executable code, canonical inputs, or raw audit records with summaries.

## Architecture and boundaries

- Python `asyncio`: `src/evidence.py` validates the charge and registry; `prompt_builder.py` builds fresh requests; `orchestrator.py` runs phases and saves artifacts. Pydantic models in `schemas.py` generate contracts via `contract_schemas.py`. `validators.py` and optional `evaluator.py` review roles. `mock.py` supplies fixtures; `llm_client.py` uses the OpenAI-compatible OpenRouter SDK. Streamlit: `app.py`, `ui/data_service.py`, `ui/pages/`.
- Accept only the canonical sheet and original F11–F18. Verify all seven complete assigned profiles before calls. Advocates share only the accepted record and common instructions, each with its own profile. All four must validate before any judge receives the same ordered submissions. No peer submissions between advocates or rulings between judges, including repairs and reviews.
- Use decision-time evidence. Separate facts, inferences, predictions, counterfactuals, norms and profile concessions. Exclude hindsight, outside sources and modern criminal law. Check each alternative's feasibility, time, military control and failure cost. IDs, copied markers, nonempty answers and evaluator approval cannot prove support. Unknown or `not_run` review is unverified.
- Limit each role to two content repairs; evaluator corrections are separately bounded. Respect shared request, timeout, concurrency and token limits. Mark failed roles explicitly; keep only validated peers on partial failure. No default or mock substitution.
- Model-written paragraphs and question answers render into existing public fields. Keep the five separate analyses for Grey Worm and Mill. A scoped repair must preserve untouched fields and be checked again as a complete candidate. Treat ambiguous or unanchored reviewer objections as human referrals. Never use check counts as proof of substantive support.

**Result integrity:** a new execution replaces the active view; uploaded and discovered local files need explicit inspection and remain unverified. Deployed history is separately selected from owner-approved, checksum-verified files; a checksum alone cannot prove provenance. Use `src/result_integrity.py` for role eligibility and `src/storage.py` for atomic writes and full bundle checks. A manifest alone cannot establish success. Preserve private attempts; never replay generation for storage recovery. Retain the [P4–P6 regressions](docs/verification/ITERATION_03_VERIFICATION.md).

**Open defects:** [P2 and P7](docs/audit/OPENCODE_INITIAL_AUDIT.md) cover unsupported prose and missing private assets. P8 now has assigned-section checks. A generated admission map identifies visible passages; the backend adds the canonical marker. Verify the prose separately. `human_review_required` stops a role. Keep local discovery off shared hosts; hosted mode and rights still need release review. The original intermittent Windows lock owner is unknown.

## Safe local verification

Windows PowerShell, repository root, disposable shell, existing `.venv` only. Obtain the ten private files via [asset setup](docs/architecture/ASSET_DISTRIBUTION.md). If installation is authorized use `.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-ui.txt`. Never install globally. Settings loads dotenv only for local live configuration. Keep it disabled during offline tests; python-dotenv 1.2.2 supports the switch.

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
$env:OPENROUTER_API_KEY = $null
$env:OPENAI_API_KEY = $null
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS = 'false'
$env:RUNS_DIR = 'runs'
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q -rs --tb=short
.\.venv\Scripts\python.exe main.py --mode mock --version v1
.\.venv\Scripts\python.exe main.py --mode mock --version v2
.\.venv\Scripts\python.exe -m streamlit run app.py
```

`RUNS_DIR` configures CLI, UI mock storage and saved-file discovery. Use a fresh private temporary directory for regression runs. `main.py --inspect-run DIRECTORY` checks an existing local bundle without generation. Never inspect, echo, log or commit `.env` contents or keys. Check authorized local results privately; never publish raw outputs. No live calls without explicit authorization and a budget. Only the trusted OpenRouter HTTPS endpoint may receive its credentials.

## Close the iteration

The total original OpenRouter budget is $5. Never infer available funds from an old report. Enforce the smaller authorized per-run limit via `MAX_COST_USD` and a provider-side limit. The local estimate cannot guarantee billing. Keep receipts private. Verify both versions offline before any authorized live check.

Add regression tests for behavior changes. Regenerate affected schemas with `.\.venv\Scripts\python.exe -m src.contract_schemas` only in authorized contract work. Check frontend loading, failure states and exports; record exact counts, skips, failures and limitations. For documentation check links, IDs, scope and sensitive content. Maintain the specification, traceability, course status, iteration record and audit index. Record intent → specification → context → plan → execution → verification → audit trail with genuine revisions and decisions.

**Done:** independently demonstrate user input, isolated agents, required outputs, three side-by-side judgments, visible failures, and authorized deployment plus a public repository with audit trail. Fixtures establish no live reasoning quality. See [milestones and current evidence](docs/COURSE_COMPLIANCE.md).
