# Session 4 · current course evidence

**29 December 2026.** Based on Session 4 slide 8 and notes, the [initial audit](audit/OPENCODE_INITIAL_AUDIT.md), the course asset pack and [Iteration 12 verification](verification/ITERATION_12_VERIFICATION.md). The six rows are independently assessed.

**PROF-11 · Two versions: PARTIAL.** Iterations 10 and 12 each demonstrated both complete panels locally on a shared freeze. Independent review and deployed operation remain open.

| Slide 8 | Requirement | Status | Evidence and remaining check |
|---|---|---|---|
| D1 | PROF-01 · Submit agreed input | PASS (offline) | P3 accepted the canonical upload and disabled invalid input. Only TRB-JS-001 is supported. |
| D2 | PROF-02 · Four advocates, three independent judges | PASS (live execution) | All seven roles ran in each version. Private checks confirmed isolation and equal ordered judge inputs within each run. See D3 for acceptance. |
| D3 | PROF-03, PROF-04 · Required role outputs | PARTIAL | All required fields and six judgments present across the two completions. [Engineering inspection](verification/ITERATION_12_VERIFICATION.md#requirement-review) found unsupported assertions, forecasts and responsibility analysis. Human approval pending. |
| D4 | PROF-05 · Separate simultaneous rulings | PASS (local) | Chrome showed three independent opinions side by side at 1440/1280 and stacked at 768/390. Six individual downloads checked. Hosted layout unverified. |
| D5 | PROF-06 · Failure visibly remains a failure | PASS (local) | Iteration 10 V1.1 blocked judging; Iteration 12 V1.1 retained only Kant and Mill with no Arendt verdict. Both reopened correctly. |
| D6 | PROF-07 · Deployed app and public repository with audit trail | PARTIAL | Signed-out GitHub API confirmed public `main` at plan `33c8467`. Final changes, rights, [deployment](DEPLOYMENT.md), instructor access and independent remote checks remain outstanding. |

## Versions and comparison

The course asset pack, **How to Use This Pack → Two versions**, requires one LLM for all seven participants in V1, seven distinct LLMs in V2, and the same charge sheet, profiles, sequence and output formats. The owner specifies one app and repository with a version selector. Session 4 slide 8 requires the public source repository with an audit trail and deployed app. Session 9 slide 25 sets the final deadline to **29 December, 23:55 IST** (timezone confirmed by the owner).

Session 8 slide 23 recommends different models to surface different blind spots; the checked materials do not specify a quality uplift threshold, a required disagreement, or a fixed comparison metric. The [before-and-after comparison](verification/ITERATION_12_VERIFICATION.md#live-comparison) reviews grounding, independence, failure and cost under the same criteria. Each iteration yielded one complete panel per version and an incomplete V1 start. Model diversity does not guarantee higher quality or disagreement.

**Checkpoint · 22 December 2026, 12:00.** [Specification](../SPECIFICATION.md), [context](../AGENTS.md) and first commits are evidenced locally. The [audit index](audit/AUDIT_INDEX.md) records actual revisions and known gaps. The revised files are uncommitted in this turn; verify the submitted revision and reviewer access. No claim of submission or acceptance.

**Final · 29 December 2026, 23:55 India time.** Incomplete. Paid work is closed. Review the private judgments, resolve D3 and release prerequisites, then verify D1–D6 on an authorized deployed revision. Record revision, URLs, date and independent results.

**Historical reports:** the [QA baseline](qa/QA_REPORT.md), [design review](qa/DESIGN_SPEC_AND_USABILITY_REPORT.md) and [frontend fixes](verification/2026-12-19-frontend-fixes.md) cover earlier states. The initial audit's D5 failure remains recorded. The original intermittent Windows trigger is still unknown. See [current traceability](verification/TRACEABILITY.md) for requirement-level gaps.
