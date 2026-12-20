# Iteration 03 — Failure visibility and result integrity

## Intent

Ensure that the Tribunal never misrepresents a failed,
incomplete or inconsistent execution as a valid judgment.

## Context

Reference:
- SPECIFICATION.md
- AGENTS.md
- docs/audit/OPENCODE_INITIAL_AUDIT.md
- docs/verification/SEMANTIC_RUBRIC.md
- Session 4 Definition of Done

## Findings addressed

- D5: Failed execution must remain visibly failed.
- E9: Previously uploaded results masking new failures.
- E10: Contradictory imported results and citations.
- E12: Windows manifest persistence failures.
- E13: Investigation of intermittent replacement errors.

## Plan

1. Reproduce the identified defects through regression tests.
2. Correct active result selection and execution precedence.
3. Validate imported result consistency.
4. Prevent failed agents from contributing invalid outputs.
5. Improve manifest persistence and recovery.
6. Verify successful, partial and failed execution paths.

## Acceptance criteria

- A new execution takes precedence over older uploads.
- Failed executions never display stale verdicts.
- Contradictory imported results are rejected or quarantined.
- Failed judges contribute no valid judgment or citations.
- Successful independent judges remain available during
  legitimate partial failures.
- Persistence errors never create false completion states.
- File-write retries never repeat model requests.
- Existing functionality and agent isolation are preserved.
- Regression tests demonstrate the corrected behaviour.

## Execution · 20 December 2026

The owner authorized relevant backend, frontend, test and engineering documentation changes for this iteration. OpenCode verified the clean `main` baseline and the committed plan above at `5d8e30bf8589841da2f534dba8abf078e3a08c63`. The original Codex and Antigravity work, [initial audit](../audit/OPENCODE_INITIAL_AUDIT.md), QA reports and existing tests remain attributable to their original authors. This section records later working-tree changes.

### Diagnosis and decisions

| Finding | Original failure and cause | Change and alternative considered |
|---|---|---|
| D5, E9 / P4 | The upload branch executed after the run button on every rerender. Even a new failure could disappear behind three old judgments. | `app.py` stages uploads until **Inspect Uploaded Result**. It clears the old output on execution and keeps the active payload, notice and source in the session. Explicit inspection also allows reusing the same file. Automatically clearing the widget or comparing filenames would make that unreliable. |
| E10 / P5 | Independent shape checks allowed missing advocates, false completion and failed-judge citations. | `src/result_integrity.py` checks cross-field consistency. `ui/data_service.py` and the judge and validation views use eligibility checks across outputs. Reject contradictory imports as a whole; filtering only the verdict column left citations and totals misleading. Preserve valid partial panels. |
| E12 / P6 | Fixed temporary names, no replacement retry, and saving the result before reports and the final manifest allowed split states. Storage faults could become model errors. | `src/storage.py`, `src/orchestrator.py` and `main.py` separate storage errors, close unique temporary files, retry only replacement, verify required artifacts, then publish the result. A complete bundle is required on reopening. Retrying generation would duplicate requests; trusting a manifest alone would miss interrupted writes. |
| E13 | The controlled open handle explains one possible Windows error. The old intermittent failures have no handle-owner trace. | Keep the cause unverified. Record stage, file category and OS code on failure without private content. Reproduce with a known reader and sample repeated normal execution. |

## Verification

The [verification record](../verification/ITERATION_03_VERIFICATION.md) details the before-fix run (**57 failed, 2 passed**), follow-up failures and full offline results. The expanded focused set passed **76/76**. Regression files: [active view and imports](../../tests/integration/test_result_integrity.py) and [storage](../../tests/unit/test_storage_integrity.py). No existing assertion was removed.

Three consecutive full suites each returned **167 passed, 0 failed, 1 skipped, 22 subtests passed**. The absent-backend fallback was inapplicable. Separate samples: **25/25** sequential backend mocks, **12/12** AppTest mocks and one additional CLI mock with read-only reopening. No spontaneous replacement error occurred in the two monitored batches. Real Windows reader denials recovered when released and blocked publication when persistent. D5, E9, E10 and E12 pass these offline checks; E13 remains unverified.

Updated the [contract](../../contracts/API_CONTRACT.md), [specification](../../SPECIFICATION.md), [agent instructions](../../AGENTS.md), [reviewer guidance](../../README.md), [architecture](../architecture/OVERVIEW.md), [handoff](../SESSION_HANDOFF.md), [traceability](../verification/TRACEABILITY.md), [course evidence](../COURSE_COMPLIANCE.md) and [audit index](../audit/AUDIT_INDEX.md). No Git writes, live execution, dependency changes, original material edits or deletion of existing runs.

## Remaining work

Preserve the failed or interrupted directory privately. Inspect it without generation; automatic resume is outside this iteration. If the intermittent denial recurs, capture sanitized filesystem and handle-owner evidence. Prioritize P8 profile identity checks before paid execution. P2 substantive review, P7 authorized installation, shared-session isolation, distribution rights and independent release verification remain open.
