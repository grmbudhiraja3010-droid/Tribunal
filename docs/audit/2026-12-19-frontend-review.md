# Iteration QA-03 — frontend review, 2026-12-19

## Intent and context

The user authorized changes to frontend-owned QA tests and asked for the three Step 8A failures to be checked against the original requirements, followed by a frontend review and a full offline test run. The original asset pack requires factual and temporal boundaries, independent judges and no merged verdict; earlier user instructions require bounded repair and consistent mock/semantic settings. The user did not revoke the earlier protection on frontend implementation files. No live API calls or Git operations were authorized.

## Plan and execution

Inspect each obsolete assertion, retain coverage of unresolved semantic limitations, replace assertions that demanded known broken behavior with assertions of the requested behavior, review seven frontend pages and data handling, add meaningful regressions for newly discovered defects, then run the full suite. Changes are in `tests/adversarial/test_backend_validators_adversarial.py`, `tests/integration/test_backend_contract_integration.py`, `tests/integration/test_ui_pages_smoke.py`, and engineering documentation under `docs/`. Frontend implementation was not changed.

The original tests demanded that malformed model output abort immediately, a recorded hindsight example pass validation, and direct settings accept mock plus semantic review while environment settings rejected it. They now check repair, detection and consistent rejection. The test still records that copied admission markers and unstructured alternative omissions require semantic review, and adds fixture-based evaluator plumbing coverage for those cases.

## Findings and verification

See `docs/verification/2026-12-19-frontend-review.md` for reproduced defects and handoff. Newly added regressions expose a frontend wrapper that silently disables mock semantic review, inconsistent failed-judge outputs being shown as verdicts, an unverified uploaded result presented as a genuine live run, and malformed inspected results crashing a page. The updated original adversarial file passed all four tests. The final full suite returned 81 passed, 5 failed, 1 skipped and 20 passing subtests; the five failures are the new frontend regressions. Requests to the user for permission to change protected frontend implementation were sent; no approval is assumed until received.

## Limitations

The semantic evaluator's offline fixture verifies feedback plumbing, not real evaluator accuracy. Uploaded/stored JSON is not authenticated merely because it is valid or contains a run ID. No runtime result should be treated as independently verified just because it claims `mode=live` or `valid=true`.
