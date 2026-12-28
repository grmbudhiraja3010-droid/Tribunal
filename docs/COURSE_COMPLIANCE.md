# Session 4 · current course evidence

**28 December 2026.** Based on Session 4 slide 8 and notes, the [initial audit](audit/OPENCODE_INITIAL_AUDIT.md), [Iteration 03 verification](verification/ITERATION_03_VERIFICATION.md) and the owner's two-version amendment. The six rows are independently assessed.

**PROF-11 · Two versions: PARTIAL.** [Iteration 06](iterations/06-agent-reliability.md) verifies one shared model versus seven distinct model IDs with intercepted SDK requests and one Streamlit app. Live success and hosted access remain open.

| Slide 8 | Requirement | Status | Evidence and remaining check |
|---|---|---|---|
| D1 | PROF-01 · Submit agreed input | PASS (offline) | P3 accepted the canonical upload and disabled invalid input. Only TRB-JS-001 is supported. |
| D2 | PROF-02 · Four advocates, three independent judges | PASS (offline) | P1 captured isolated requests with identical judge inputs. P8 now rejects incorrect profile extracts. |
| D3 | PROF-03, PROF-04 · Required role outputs | PARTIAL | Schemas check structure; P2 accepted evasions, unsupported assertions and meaningless answers. Apply the [rubric](verification/SEMANTIC_RUBRIC.md); live quality unverified. |
| D4 | PROF-05 · Separate simultaneous rulings | PASS (offline) | `ui/pages/judge_reports.py` and AppTest show three columns without aggregation. Repeat on the hosted build. |
| D5 | PROF-06 · Failure visibly remains a failure | PASS (offline) | P4–P6 regressions: a retained upload cannot restore old verdicts on rerun, failed judges are excluded, and interrupted storage cannot reopen as success. Tested with AppTest and controlled Windows locks. Recheck after deployment. |
| D6 | PROF-07 · Deployed app and public repository with audit trail | UNVERIFIED | Local history exists. No independent verification of both URLs, revision, public audit trail or hosted behavior. Rights, setup and session isolation block release readiness. |

**Checkpoint · 22 December 2026, 12:00.** [Specification](../SPECIFICATION.md), [context](../AGENTS.md) and first commits are evidenced locally. The [audit index](audit/AUDIT_INDEX.md) records actual revisions and known gaps. The revised files are uncommitted in this turn; verify the submitted revision and reviewer access. No claim of submission or acceptance.

**Final · 29 December 2026, 23:55** (updated, Session 9 slide 25). Incomplete. [Iteration 05](iterations/05-live-tribunal.md) ended with zero accepted advocates. Verify D3 and both versions with authorized runs. Resolve release prerequisites and verify D1–D6 on the deployed revision. Record revision, URLs, date and independent results. Neither the local tracking branch nor successful fixture runs prove publication.

**Historical reports:** the [QA baseline](qa/QA_REPORT.md), [design review](qa/DESIGN_SPEC_AND_USABILITY_REPORT.md) and [frontend fixes](verification/2026-12-19-frontend-fixes.md) cover earlier states. The initial audit's D5 failure remains recorded. The original intermittent Windows trigger is still unknown. See [current traceability](verification/TRACEABILITY.md) for requirement-level gaps.
