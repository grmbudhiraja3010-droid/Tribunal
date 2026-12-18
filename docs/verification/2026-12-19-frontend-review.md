# Frontend review — 2026-12-19

Scope: reviewed `app.py`, frontend data/contract handling and all seven page modules against `SPECIFICATION.md`, `contracts/API_CONTRACT.md`, and the original evidence and failure requirements. Used the existing offline Streamlit AppTest tests and added regression tests; no live model API request or Git operation was made. The user authorized QA-test edits but had previously protected frontend implementation files, so no `app.py` or `ui/` implementation was changed during this review.

## Findings

1. **Failed judge with a retained verdict is displayed.** If an inspected result contains a judge submission alongside `agent_states.kant=FAILED` or `validations.kant.valid=false`, `ui/pages/judge_reports.py` displays the verdict because it checks failure only when the submission is absent. `ui/pages/case_overview.py` and markdown report exporters can also show the supplied verdict. The real backend normally omits failed judges, but saved/uploaded results are untrusted. `inspect_run_contract_health` does not flag this contradiction. New regression tests check both health reporting and verdict suppression.
2. **Uploaded live claims are presented as verified.** The result uploader accepts arbitrary JSON; a file declaring `mode=live` and `execution_state=COMPLETED` triggers an unqualified live-completion banner in `app.py`. The data itself does not prove provenance. A new AppTest checks the banner must not claim live execution solely from an unverified uploaded file.
3. **Malformed result shapes can crash rendering.** A syntactically valid inspected JSON file with `judges` as a string raises `AttributeError` in the case overview and judge page. Upload validation or fail-safe normalization is needed before renderers assume nested types. A new AppTest exercises the case overview with this input.
4. **Frontend wrapper silently changes mock-plus-semantic configuration.** `ui/data_service.try_run_backend_tribunal` converts `semantic_review=True` to `False` in mock mode, bypassing the backend's explicit rejection and running the mock provider. The normal UI does not expose this combination, but the wrapper is a callable interface. A new integration test requires a failure without provider calls.

Existing tests exercise mock execution, seven-page navigation, charge-sheet input guard, side-by-side judgments, partial/failed runs, and export generation. These passing paths do not establish robustness of arbitrary imported results or authenticity of a live result. Semantic reviewers remain fallible; mock runs are fixtures.

## Actual test results

The updated independent backend adversarial file passed: **4 passed**. The complete offline suite after the QA changes returned **81 passed, 5 failed, 1 skipped, 20 subtests passed**. The five new failing regressions correspond to the four frontend findings above (the failed-judge finding has separate contract and rendering checks). These failures are retained rather than weakening the tests. Run with `.\.venv\Scripts\python.exe -m pytest -q --tb=line`.

## Handoff

The frontend owner should validate imported/stored result shapes and cross-field invariants before display; suppress failed or unvalidated judge output across overview, judge views and exports; label unverified imported result provenance; and reject incompatible wrapper configuration without silently changing it. Re-run the full suite, including the new tests, after the corrections. A UI result still cannot prove actual live model provenance without a trusted source and integrity mechanism.
