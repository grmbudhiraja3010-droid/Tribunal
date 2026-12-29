# Tribunal handoff · 29 December 2026

**Current · [Iteration 16](iterations/16-credit-compatibility.md) · existing Render service update pending.**
Plan `443e94b` followed `53a7cb7`. The owner localized the failure to `/credits` HTTP 403 and reported a valid non-resetting key limit. The [hosted preflight](DEPLOYMENT.md#protected-instructor-live-access) still checks the full key and applied-budget reservation; only the documented credits-visibility denial allows dispatch without the account balance. No real provider calls or deployment in this turn.

**Previous · [Iteration 15](iterations/15-final-usability-and-live-fix.md).**
Result switching is independent of future setup and preserves the fresh session panel. The owner deployed the application; the strict preflight of that release blocked restricted keys at `/credits`.

**Previous · [Iteration 14](iterations/14-protected-live-execution.md).**
Clean owner plan `fee209a`. Preserve `runs/tribunal-assets.json` and the new `runs/deployment/v1-snapshot.json` and `runs/deployment/v2-snapshot.json` privately. Upload only with rights, then verify both previous-result buttons in the existing service. Enable paid access only after confirming the shared OpenRouter key and account controls in the [runbook](DEPLOYMENT.md#protected-instructor-live-access). No new provider calls; hosted live tests were mocked. Verify the actual deployed revision, instructor access and provider behavior separately.

**Previous · [Iteration 13](iterations/13-submission-readiness.md).**
Plan `56d4d06`, implementation `514c012`. Reviewer instructions and Linux startup verified locally. Historical snapshots were inspected through authorized uploads; the owner reports that the baseline is now deployed on Render Free.

**Previous · [Iteration 12](verification/ITERATION_12_VERIFICATION.md) · PARTIAL.**
Plan `33c8467`; work committed as `5d6b51b`. Preserve `runs/iteration12-33c8467/` privately: freeze, receipts, three bundles, eight reports and four snapshots (including a copy of the historical failed result). USD 0.439755880 reconciled. Paid activity remains closed.

**Previous · [Iteration 11](iterations/11-final-release.md) · PARTIAL.**
Owner plan and clean baseline `ba07f5a`. The working tree has offline-only evidence and reviewer prompt changes, clearer first-visit actions, and synthetic README screenshots. The two earlier live panels still have substantive defects. D3 remains partial; D6 awaits authorization, rights, provisioning and remote verification. See the [institutional-host procedure](DEPLOYMENT.md) and [course comparison requirements](COURSE_COMPLIANCE.md#versions-and-comparison). Stop for owner review; paid activity remains closed.

**Previous · [Iteration 10 verification](verification/ITERATION_10_VERIFICATION.md) · PARTIAL.**
Owner plan `f559358` followed `fb0d51e`; implementation was committed as `7377e87`.
The [guide](USER_GUIDE.md) covers four sections. Keep the three original bundles,
six judgment reports, freeze, receipts and five calibration probes private in
`runs/iteration10-f559358/`. V2.1 and V1.2 completed under identical conditions;
V1.1 failed before judging. The runtime remained frozen through verification.
The reviewer missed substantive defects, particularly prediction, institutional
authority and source attribution. Review [R01–R44](verification/ITERATION_10_VERIFICATION.md#requirement-review)
against the private reports. No academic approval or collective verdict.

USD 0.587494180 reconciled. Paid activity closed. No release actions authorized.
Use the [deployment runbook](DEPLOYMENT.md) only after resolving rights, private
provisioning, hosted controls and owner authorization.

**Previous · [Iteration 09 verification](verification/ITERATION_09_VERIFICATION.md).**
Owner plan `46050de`, implementation subsequently committed as `fb0d51e`. Both versions completed
on freeze 2; V2.1 stopped before judging, V1.1 withheld Mill. All starts and
diagnostic slots consumed. No further paid activity under this plan.
Keep `runs/iteration09-46050de/` private; `review/` contains eight separate
judgment reports. Preserve wire captures, ledgers and both freezes.

Owner review: compare the [per-version findings](verification/ITERATION_09_VERIFICATION.md#requirement-review)
with the original case and reports. Priorities: Mill's timing and welfare
analysis, both Q44 answers, Jon's F17 contradiction, assumptions about
institutions and the reviewer misses. Grounding and scoped reconstruction
changed after the live freeze. Final suite 342 passed, 1 skipped, 22 subtests
passed; mock V1 and V2 inspected. Release and independent academic approval
remain open. Review the working tree and commit a genuine plan before a new
development run. Use the private Markdown index described in AGENTS.md.

## Historical · Iteration 08

Start at [Iteration 08](iterations/08-live-reliability-completion.md), the [verification report](verification/ITERATION_08_VERIFICATION.md) and [course status](COURSE_COMPLIANCE.md). Owner plan `f18175a`; subsequent edits are uncommitted. Phase 1B PARTIAL: V1 completed with reasoning defects. V2 reached all judges twice but retained only Kant and Mill on each start. Grey Worm's replacement is `openai/gpt-6-luna`. No V2 starts or diagnostics remain. No permission to resume or spend from the unused allocation.

Inspect Arendt's unresolved referral privately. Review Jon's forecast, Grey Worm's prisoner rationale, Mill's timing and consequences, and Arendt's account of individual responsibility in V1. Preserve all historical bundles and the two freeze manifests. Latest counterfactual and judicial basis checks are offline-only. Further execution requires a fresh decision on limits and a fixed shared revision. Earlier handoffs below describe historical states only.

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
