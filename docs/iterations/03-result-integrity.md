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

## Verification

Pending OpenCode execution.