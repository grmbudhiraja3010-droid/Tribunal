# Tribunal handoff · 28 December 2026

Start at [Iteration 07](iterations/07-live-functional-completion.md), the [verification report](verification/ITERATION_07_LIVE_VERIFICATION.md) and [course status](COURSE_COMPLIANCE.md). Owner plan `17d0717`; subsequent edits are uncommitted. Phase 1 PARTIAL: V1 completed once with significant evidence defects. V2 stopped twice at advocacy; no V2 judgments exist. Both versions used all authorized starts. The final checks were tested offline. Do not resume an old run or infer permission from unused funds.

First review the original V1 judgments privately, especially F16, Q37 and Q44. Assess the rejected Grey Worm submissions against F11/F13 and the admissions, and review successful candidates for missed errors. Further execution requires a fresh decision on limits and a fixed shared revision. Preserve the four original bundles unchanged. Earlier handoffs below describe historical states only.

Before another development run, record this work and the next plan in Git. Preserve the private pack, slides, runs and credentials. Verify current catalog IDs, strict schemas, processing rights and an explicit spending ceiling before any paid trial. Apply the [review rubric](verification/SEMANTIC_RUBRIC.md) and [calibration procedure](verification/EVALUATOR_CALIBRATION.md). Require separate release authorization, private hosting controls and independent signed-out repository and approved app access checks. Updated deadline: **29 December 2026, 23:55**.

## Previous handoff · 20 December 2026

Current through [Iteration 03](iterations/03-result-integrity.md). OpenCode is the primary development agent and implemented the result-integrity changes. The earlier implementation is credited to Codex and Antigravity. Read [AGENTS.md](../AGENTS.md) for ownership, the mandatory owner-prepared commit before each agent run, and safe offline commands.

## What a reviewer can verify

- Local `main` had six commits through `5d8e30b` before this turn's edits. `9b9a6ff` records the prior documentation changes; `5d8e30b` is the Iteration 03 **plan**. The subsequent implementation, tests and records are working-tree changes. No Git writes in this turn. See [revision evidence](audit/AUDIT_INDEX.md).
- Checkpoint **22 December 2026, 12:00**: local documents and initial commits exist; confirm the intended submitted revision and reviewer access. Final **24 December 2026, 23:59**: [course criteria](COURSE_COMPLIANCE.md) remain incomplete. Public availability and deployment are unverified.
- [Iteration 03 verification](verification/ITERATION_03_VERIFICATION.md): three suites each returned **167 passed, 0 failed, 1 skipped, 22 subtests passed**; backend-absent fallback skipped because the backend was available. `pip check` reported no broken requirements. Offline fixtures do not establish live reasoning or evaluator quality.
- The [current architecture](architecture/OVERVIEW.md) includes charge-sheet input, seven pages, separate judge columns and explicit normal failure handling. [Traceability](verification/TRACEABILITY.md) distinguishes the current checks from the [acceptance targets](../SPECIFICATION.md).

## What remains unsafe or unverified

Use the [initial audit](audit/OPENCODE_INITIAL_AUDIT.md) for the historical reproduction steps.

1. **P4, P5 — active results.** New execution takes precedence. Use explicit inspection for older files. Rejected files leave the active view unchanged. Imported results remain unverified. Session state does not survive a new Streamlit session.
2. **P6 — interrupted writes.** Controlled WinError 5 denials recovered when released; persistent denials blocked publication. The historical trigger is unknown. Use `main.py --inspect-run DIRECTORY` to check all local records. A lone result file cannot establish completion. No automatic resume.
3. **P8, P2 — identity and substance.** A wrong or empty profile can pass the substring test. Placeholder reasoning, hindsight, modern law, irrelevant citations and unsupported certainty can pass deterministic checks. Review every applicable item using the [rubric](verification/SEMANTIC_RUBRIC.md). `not_run` means unevaluated.
4. **P7 and hosting.** Obtain the ten [private files](architecture/ASSET_DISTRIBUTION.md). A source-only export failed. Fresh installation, sharing rights, session isolation and retention controls remain unresolved. The UI lists shared local history and exposes downloads; keep it local pending review.

## Next authorized work

Prioritize P8 profile preflight, extend P2 review and rehearse private installation. Resolve distribution permissions and hosting isolation before release. Iteration 03 permission to change frontend and integration code does not authorize future edits to Antigravity-owned files.

Use the [README](../README.md) in a disposable PowerShell session; the CLI normally calls dotenv for execution even offline. `RUNS_DIR` configures the CLI, UI mock runs and discovery. Keep credentials, case files, slides and raw artifacts private. Do not use live mode, publish or deploy without explicit authorization.

An ideal live run would use seven generation requests, or fourteen total with one evaluation each, before repairs or transport retries. `MAX_API_ATTEMPTS` is shared; `MAX_OUTPUT_TOKENS` limits one request. Neither establishes cost. Model availability, strict structured-output support, latency, usage and quality have no verified live measurement.

## Historical context

The 19 December handoff described an index-lock denial and no local commit at that time. Later local history supersedes that snapshot. The [earlier frontend verification](verification/2026-12-19-frontend-fixes.md) records real fixes and intermittent failures. The later P4–P6 probes extend its scope. Dated QA, decision and audit reports retain their original observations.
