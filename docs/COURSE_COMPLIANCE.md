# Session 4 · current course evidence

**28 December 2026.** Based on Session 4 slide 8 and notes, the [initial audit](audit/OPENCODE_INITIAL_AUDIT.md), [Iteration 03 verification](verification/ITERATION_03_VERIFICATION.md) and the owner's two-version amendment. The six rows are independently assessed.

**PROF-11 · Two versions: PARTIAL.** [Iteration 07](verification/ITERATION_07_LIVE_VERIFICATION.md) verified all configured routes in live schema probes. One V1 run reached all seven participants. Both V2 runs reached four distinct advocates and stopped before judging. The final code has offline coverage in the same Streamlit app.

| Slide 8 | Requirement | Status | Evidence and remaining check |
|---|---|---|---|
| D1 | PROF-01 · Submit agreed input | PASS (offline) | P3 accepted the canonical upload and disabled invalid input. Only TRB-JS-001 is supported. |
| D2 | PROF-02 · Four advocates, three independent judges | PARTIAL | V1 live delivery verified. V2 judges blocked. Both routing paths pass offline isolation checks. |
| D3 | PROF-03, PROF-04 · Required role outputs | PARTIAL | The [rubric](verification/SEMANTIC_RUBRIC.md) exposed unsupported facts, forecasts and incomplete alternative analysis in accepted outputs. V2 lacks a complete panel. |
| D4 | PROF-05 · Separate simultaneous rulings | PARTIAL | AppTest showed three independent V1 live reports and both mock panels. V2 has no live rulings to display. |
| D5 | PROF-06 · Failure visibly remains a failure | PASS (local) | Three failed live bundles reopened with no verdicts in AppTest. P4–P6 regressions retained. Repeat on hosted revision. |
| D6 | PROF-07 · Deployed app and public repository with audit trail | BLOCKED | No release authorization in Phase 1 or independent verification of both URLs, submitted revision and hosted behavior. Rights and private setup remain open. |

**Checkpoint · 22 December 2026, 12:00.** [Specification](../SPECIFICATION.md), [context](../AGENTS.md) and first commits are evidenced locally. The [audit index](audit/AUDIT_INDEX.md) records actual revisions and known gaps. The revised files are uncommitted in this turn; verify the submitted revision and reviewer access. No claim of submission or acceptance.

**Final · 29 December 2026, 23:55 India time** (updated, Session 9 slide 25). Incomplete. Both Phase 1 start limits are exhausted. Obtain independent review, address the V2 failure and establish matched live evidence under new authorization. Resolve release prerequisites and verify D1–D6 on the deployed revision. Record revision, URLs, date and independent results.

**Historical reports:** the [QA baseline](qa/QA_REPORT.md), [design review](qa/DESIGN_SPEC_AND_USABILITY_REPORT.md) and [frontend fixes](verification/2026-12-19-frontend-fixes.md) cover earlier states. The initial audit's D5 failure remains recorded. The original intermittent Windows trigger is still unknown. See [current traceability](verification/TRACEABILITY.md) for requirement-level gaps.
