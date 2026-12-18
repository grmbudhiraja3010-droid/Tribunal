# Retrospective: work before Session 4 update

This reconstruction is based on the conversation, current files, and `docs/qa/QA_REPORT.md`; there was no Git repository or commit history at inspection. Exact historical timestamps, complete prompts, and intermediate file states are unavailable.

## Iteration A: backend and contracts (retrospective)

- Intent: implement an evidence-grounded Tribunal with four independent advocates and three independent judges.
- Specification/context: user request and `assets/original_asset_pack.md`; Session 4 presentation was not supplied at that point.
- Prompt summary: create contracts first; implement asyncio, OpenRouter, schemas, evidence, isolation, bounded repairs and offline tests; do not call the live API or change frontend-owned files.
- Plan: contracts, case/profile extraction, implementation, mock tests. Changes: `contracts/`, `src/`, `prompts/`, `tests/unit/`, `main.py`, requirements and environment example.
- Verification: initial package installation was blocked by sandbox networking; three asset checks and compilation passed. An earlier recorded full offline run later passed 52 tests with one skip and four subtests; this is the result reported in the conversation, not a reconstructed command log.
- Failures and corrections: missing dependencies were later installed into `.venv` from compatible existing local Python 3.13 packages. Semantic validity remained unverified; no live request was made.
- Human decisions: the user supplied the asset pack after its initial file was empty, selected OpenRouter, limited repairs to two and prohibited live calls.

## Iteration B: frontend and independent QA (retrospective)

- Intent/context: the user assigned frontend and independent QA to Antigravity; the resulting files are `app.py`, `ui/`, `tests/integration/`, `tests/adversarial/`, and `docs/qa/QA_REPORT.md`.
- Prompt summary and plan: exact prompt and internal plan are unavailable; the user later requested frontend/backend integration and independent QA review.
- Changes: frontend, QA fixtures and tests were present on disk when inspected. Their precise creation order and actual agent interactions are not independently established here.
- Verification: `docs/qa/QA_REPORT.md` records its own earlier results; current baseline on 2026-12-18 was `.venv\Scripts\python.exe -m pytest -q`: **56 passed, 1 skipped, 4 subtests passed**.
- Remaining limitations: several independent tests explicitly document current validation gaps by asserting that invalid material is accepted; they are not evidence that the gaps are fixed.
- Human decisions: user retained frontend ownership with Antigravity and prohibited live API calls.
