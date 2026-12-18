# Frontend fix handoff and verification — 2026-12-19

Audience: Antigravity and the Tribunal project owner. The user authorized targeted changes to `app.py` and `ui/` after the issues in `docs/verification/2026-12-19-frontend-review.md` were reproduced. Existing UI layout and styling were retained. No live model API calls, Git commits or pushes were made.

## Changed implementation files

- `app.py`: validates the nested result shape before rendering or accepting an upload; handles unreadable saved JSON; identifies uploaded and saved result files as unverified rather than asserting that a claimed live mode proves execution.
- `ui/data_service.py`: adds result-shape validation and a shared judgment-display guard, flags contradictory failed/unvalidated judge outputs, filters those outputs from displayed snapshots and reports without mutating the original record, and rejects mock plus semantic review before calling a provider.
- `ui/pages/judge_reports.py` and `ui/pages/case_overview.py`: use the shared guard so a failed, blocked, invalid or unvalidated judge's verdict is not rendered. Successfully validated independent judgments remain available.
- `ui/pages/execution_logs.py`: displays a filtered result payload and withholds failed-judge attempt artifacts from the UI; it does not associate an uploaded JSON file with local artifacts using a self-reported run ID. Underlying audit files remain unchanged.
- `ui/pages/download_reports.py`: exports a filtered JSON snapshot and reports; exports derived from uploaded or saved files include an unverified-source annotation.

## QA changes and actual results

- Added coverage in `tests/integration/test_backend_contract_integration.py` for malformed nested result inputs and the incompatible settings path.
- Added tests in `tests/integration/test_ui_pages_smoke.py` for unverified mock/live imports, failed-judge suppression and non-mutating filtered exports. The five regressions recorded in the prior review now pass.
- Updated `tests/adversarial/test_ui_resilience.py` to require an invalid failed judgment to be withheld, while retaining its malformed-input and escaping assertions. The previous assertion required the invalid verdict to appear in an export, which conflicted with the user's explicit failure-handling requirement.
- Latest full offline suite: `.\.venv\Scripts\python.exe -m pytest -q --tb=short` → **91 passed, 1 skipped, 22 subtests passed**. The skip is the backend-unavailable fallback test, inapplicable when the backend is installed.
- An earlier full-suite repetition had one intermittent mock-run failure: Windows returned `PermissionError` while the backend replaced `manifest.json.tmp` with `manifest.json`. In a separate 12-run AppTest check, two mock runs returned the same failure. The cause was not established. The backend checkpoint implementation was not changed under this frontend-only request; investigate the Windows file-replacement behavior before relying on repeated runs.

Shape validation and a source label are not cryptographic authentication. Saved or uploaded results remain user-supplied evidence, and their claims of validity or live execution cannot be independently established from JSON alone. Semantic review remains fallible and optional. Failed candidate outputs are hidden in the frontend and exports; the on-disk audit artifacts are not altered.
