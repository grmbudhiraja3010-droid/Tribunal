# Iteration UI-04 — targeted frontend fixes, 2026-12-19

## Intent, specification, context and plan

The user explicitly authorized fixes to the four issues recorded in `docs/verification/2026-12-19-frontend-review.md`: failed-judge verdict display, unverified uploaded JSON, malformed result handling and inconsistent mock/semantic configuration. The user required minimal changes, preservation of visual layout and existing tests, documentation for Antigravity, full offline verification, and no live calls, commits or pushes. The implementation plan was to centralize judgment visibility and result-shape checks, apply them to affected UI surfaces, preserve provenance warnings, and run the complete test suite.

## Execution and verification

Changed `app.py`, `ui/data_service.py`, and the case overview, judge reports, execution logs and download reports pages. Added targeted QA checks and corrected one old adversarial assertion that demanded export of an invalid failed verdict; its input validation and escaping coverage remains. Exact file details and the Antigravity handoff are in `docs/verification/2026-12-19-frontend-fixes.md`.

The first full offline suite returned **89 passed, 1 skipped, 22 subtests passed**. After further regressions were added, an intermediate full run reported one intermittent mock-run failure; the latest run returned **91 passed, 1 skipped, 22 subtests passed**. The skip is the backend-unavailable fallback path. In a separate 12-run check, two mock runs also failed with Windows `PermissionError` replacing the backend manifest. Its cause remains unverified and the backend was not changed under this frontend-only request. No live model call or Git commit/push occurred.

## Remaining limitations and decisions

The frontend labels inspected files as unverified; it does not authenticate their origin. It hides failed judge outputs from display and exports while preserving original local audit files. Semantic review and factual entailment remain fallible, and this offline verification does not establish live-model quality. The user explicitly authorized the frontend fixes in the active conversation.
