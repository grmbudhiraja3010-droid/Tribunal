# Session 4 · current course evidence

**29 December 2026.** Based on Session 4 slide 8 and notes, the [initial audit](audit/OPENCODE_INITIAL_AUDIT.md), the course asset pack and [Iteration 11 offline verification](iterations/11-final-release.md). The six rows are independently assessed.

**PROF-11 · Two versions: PARTIAL.** [Iteration 10](verification/ITERATION_10_VERIFICATION.md) demonstrated both complete panels locally on the same freeze. Independent review and deployed operation remain open.

| Slide 8 | Requirement | Status | Evidence and remaining check |
|---|---|---|---|
| D1 | PROF-01 · Submit agreed input | PASS (offline) | P3 accepted the canonical upload and disabled invalid input. Only TRB-JS-001 is supported. |
| D2 | PROF-02 · Four advocates, three independent judges | PASS (live execution) | All seven roles ran in each version. Private checks confirmed isolation and equal ordered judge inputs within each run. See D3 for acceptance. |
| D3 | PROF-03, PROF-04 · Required role outputs | PARTIAL | All required fields and six judgments present across the two completions. [Engineering inspection](verification/ITERATION_10_VERIFICATION.md#requirement-review) found unsupported assertions, forecasts and responsibility analysis. Human approval pending. |
| D4 | PROF-05 · Separate simultaneous rulings | PASS (local) | Chrome showed three independent opinions side by side at 1440/1280 and stacked at 768/390. Six individual downloads checked. Hosted layout unverified. |
| D5 | PROF-06 · Failure visibly remains a failure | PASS (local) | V1.1 blocked judging, retained Jon and Daenerys, and showed no verdicts. A partial historical panel retained two eligible judges. P4–P6 regressions retained. |
| D6 | PROF-07 · Deployed app and public repository with audit trail | BLOCKED | The [protected-host procedure](DEPLOYMENT.md) is prepared. Release, rights, reviewer access, and independent verification of both URLs are pending. |

## Versions and comparison

The course asset pack, **How to Use This Pack → Two versions**, requires one LLM for all seven participants in V1, seven distinct LLMs in V2, and the same charge sheet, profiles, sequence and output formats. The owner specifies one app and repository with a version selector. Session 4 slide 8 requires the public source repository with an audit trail and deployed app. Session 9 slide 25 sets the final deadline to **29 December, 23:55 IST** (timezone confirmed by the owner).

Session 8 slide 23 recommends different models to surface different blind spots; the checked materials do not specify a quality uplift threshold, a required disagreement, or a fixed comparison metric. Present both outputs and compare grounding, independence, failure and cost with the same review criteria. The [Iteration 10 comparison](verification/ITERATION_10_VERIFICATION.md#requirement-review) is engineering evidence from one completed panel per version, plus a failed V1 start. Model diversity does not guarantee higher quality or disagreement. Iteration 11 added offline-only changes.

**Checkpoint · 22 December 2026, 12:00.** [Specification](../SPECIFICATION.md), [context](../AGENTS.md) and first commits are evidenced locally. The [audit index](audit/AUDIT_INDEX.md) records actual revisions and known gaps. The revised files are uncommitted in this turn; verify the submitted revision and reviewer access. No claim of submission or acceptance.

**Final · 29 December 2026, 23:55 India time.** Incomplete. Paid work is closed. Review the private judgments, resolve D3 and release prerequisites, then verify D1–D6 on an authorized deployed revision. Record revision, URLs, date and independent results.

**Historical reports:** the [QA baseline](qa/QA_REPORT.md), [design review](qa/DESIGN_SPEC_AND_USABILITY_REPORT.md) and [frontend fixes](verification/2026-12-19-frontend-fixes.md) cover earlier states. The initial audit's D5 failure remains recorded. The original intermittent Windows trigger is still unknown. See [current traceability](verification/TRACEABILITY.md) for requirement-level gaps.
