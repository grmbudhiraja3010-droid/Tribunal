# Session 4 · current course evidence

**20 December 2026.** Based on slide 8 and its notes in the private Session 4 deck, the [initial audit](audit/OPENCODE_INITIAL_AUDIT.md) and [Iteration 02](iterations/02-specification.md). The six rows are independently assessed. No outstanding implementation finding was closed by this documentation revision.

| Slide 8 | Requirement | Status | Evidence and remaining check |
|---|---|---|---|
| D1 | PROF-01 · Submit agreed input | PASS (offline) | P3 accepted the canonical upload and disabled invalid input. Only TRB-JS-001 is supported. |
| D2 | PROF-02 · Four advocates, three independent judges | PASS (offline) | P1 captured seven separated requests and identical judge inputs. Correct profile installation remains a separate P8 defect. |
| D3 | PROF-03, PROF-04 · Required role outputs | PARTIAL | Schemas check structure; P2 accepted evasions, unsupported assertions and meaningless answers. Apply the [rubric](verification/SEMANTIC_RUBRIC.md); live quality unverified. |
| D4 | PROF-05 · Separate simultaneous rulings | PASS (offline) | `ui/pages/judge_reports.py` and AppTest show three columns without aggregation. Repeat on the hosted build. |
| D5 | PROF-06 · Failure visibly remains a failure | FAIL | P4 hid a fresh failure behind old rulings. P5 retained failed-role citations; P6 left contradictory disk state. Require new regression evidence across views and exports. |
| D6 | PROF-07 · Deployed app and public repository with audit trail | UNVERIFIED | Local history exists. No independent verification of both URLs, revision, public audit trail or hosted behavior. Rights, setup and session isolation block release readiness. |

**Checkpoint · 22 December 2026, 12:00.** [Specification](../SPECIFICATION.md), [context](../AGENTS.md) and first commits are evidenced locally. The [audit index](audit/AUDIT_INDEX.md) records actual revisions and known gaps. The revised files are uncommitted in this turn; verify the submitted revision and reviewer access. No claim of submission or acceptance.

**Final · 24 December 2026, 23:59.** Incomplete. Resolve D3/D5 and release prerequisites, then verify D1–D6 on an authorized release. Record revision, URLs, date and independent results. Neither the local tracking branch nor successful fixture runs prove publication.

**Historical reports:** the [QA baseline](qa/QA_REPORT.md), [design review](qa/DESIGN_SPEC_AND_USABILITY_REPORT.md) and [frontend fixes](verification/2026-12-19-frontend-fixes.md) cover earlier states. Old failed assertions and Git initialization problems describe those runs. P4 supersedes the earlier D5 assessment. See [current traceability](verification/TRACEABILITY.md) for requirement-level gaps.
