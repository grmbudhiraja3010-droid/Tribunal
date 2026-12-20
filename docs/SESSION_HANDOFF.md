# Tribunal handoff · 20 December 2026

Current through [Iteration 02](iterations/02-specification.md), a documentation turn. OpenCode is the primary development agent going forward. The implementation predates the transition and is credited to Codex and Antigravity. Read [AGENTS.md](../AGENTS.md) for ownership, the mandatory owner-prepared commit before each agent run, and safe offline commands.

## What a reviewer can verify

- Local `main` had four commits through `a72aeab` before this turn's edits. `89e9c2d` includes the earlier specification and context; `6d7a814` records the transition plan, `fd0c9e4` the initial audit, and `a72aeab` the **plan** for Iteration 02. The revised documents are working-tree changes. No Git writes in this turn. See [revision evidence](audit/AUDIT_INDEX.md).
- Checkpoint **22 December 2026, 12:00**: local documents and initial commits exist; confirm the intended submitted revision and reviewer access. Final **24 December 2026, 23:59**: [course criteria](COURSE_COMPLIANCE.md) remain incomplete. Public availability and deployment are unverified.
- [Iteration 02 verification](iterations/02-specification.md): **91 passed, 0 failed, 1 skipped, 22 subtests passed**; backend-absent fallback skipped because the backend was available. `pip check` reported no broken requirements. Offline fixtures do not establish live reasoning or evaluator quality.
- The [current architecture](architecture/OVERVIEW.md) includes charge-sheet input, seven pages, separate judge columns and explicit normal failure handling. [Traceability](verification/TRACEABILITY.md) distinguishes the current checks from the [acceptance targets](../SPECIFICATION.md).

## What remains unsafe or unverified

Use the [initial audit](audit/OPENCODE_INITIAL_AUDIT.md) for reproduction steps. No fixes were made during Iteration 02.

1. **P4, P5 — active results.** A retained result upload can hide a new failure behind three old rulings. Imported data can contradict its lifecycle or omit an advocate. Failed-judge citations can still appear. Clear inspected uploads before demonstrations and check the source. This workaround is insufficient for D5.
2. **P6 — interrupted writes.** Holding the Windows manifest open reproduced WinError 5 and conflicting final artifacts. The historical intermittent trigger is unknown. A lone result file cannot establish completion; no automatic recovery exists.
3. **P8, P2 — identity and substance.** A wrong or empty profile can pass the substring test. Placeholder reasoning, hindsight, modern law, irrelevant citations and unsupported certainty can pass deterministic checks. Review every applicable item using the [rubric](verification/SEMANTIC_RUBRIC.md). `not_run` means unevaluated.
4. **P7 and hosting.** Obtain the ten [private files](architecture/ASSET_DISTRIBUTION.md). A source-only export failed. Fresh installation, sharing rights, session isolation and retention controls remain unresolved. The UI lists shared local history and exposes downloads; keep it local pending review.

## Next authorized work

First coordinate P4/P5 regressions with Antigravity, which owns `app.py`, `ui/`, integration/adversarial tests and `docs/qa/`. Earlier targeted permission does not authorize future edits. Then address P6 consistency and P8 preflight, extend P2 review and rehearse private installation. Resolve distribution permissions and hosting isolation before release.

Use the [README](../README.md) in a disposable PowerShell session; the CLI normally calls dotenv even offline. Environment settings allow `RUNS_DIR`, while UI mock runs and discovery use project `runs/`. Keep credentials, case files, slides and raw artifacts private. Do not use live mode, publish or deploy without explicit authorization.

An ideal live run would use seven generation requests, or fourteen total with one evaluation each, before repairs or transport retries. `MAX_API_ATTEMPTS` is shared; `MAX_OUTPUT_TOKENS` limits one request. Neither establishes cost. Model availability, strict structured-output support, latency, usage and quality have no verified live measurement.

## Historical context

The 19 December handoff described an index-lock denial and no local commit at that time. Later local history supersedes that snapshot. The [earlier frontend verification](verification/2026-12-19-frontend-fixes.md) records real fixes and intermittent failures. The later P4–P6 probes extend its scope. Dated QA, decision and audit reports retain their original observations.
