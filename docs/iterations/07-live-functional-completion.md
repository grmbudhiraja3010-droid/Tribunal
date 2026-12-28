# Iteration 07 — Live functional completion and verification

## Intent

Demonstrate both professor-required Tribunal versions
using actual language models and resolve implementation
defects preventing successful execution.

## Context

Iteration 05 established live provider connectivity
but all four advocates failed validation.

Iteration 06 implemented improved agent reliability,
dual-version routing, validation and expenditure controls.

Offline verification reported 191 passing tests.

## Mandatory requirements

- Version 1 uses one LLM for all seven participants.
- Version 2 uses seven distinct participant LLMs.
- Both versions operate in the same application.
- Common evidence, role profiles, prompts, workflow,
  evaluation criteria and guardrails.
- Four independent advocates.
- Three independent judges.
- No combined verdict.
- Explicit failure reporting.
- Final judgment remains with the user.

## Authorized work

- Review existing implementation and outstanding defects.
- Verify provider and production schema compatibility.
- Execute controlled live verification of both versions.
- Diagnose and correct genuine implementation defects.
- Improve prompts, validation and bounded repair behaviour.
- Add regression tests.
- Record actual results, usage and expenditure.
- Update engineering documentation and audit evidence.

## Budget

Last confirmed API key allowance: approximately USD 4.83.

Maximum additional Phase 1 spending allocation: USD 1.50.

Maximum two complete execution attempts per version,
subject to the combined phase spending allocation.

No unlimited retries or automatic model escalation.

## Acceptance criteria

- Each version completes a genuine live execution.
- Four accepted advocates and three independent judges
  per successful version.
- Actual participant model identities verified.
- Evidence grounding and role fidelity assessed.
- Failure paths remain explicit.
- Existing tests preserved.
- Actual outcomes recorded without fabricated success.

## Restrictions

- No publication or deployment during this iteration.
- No unauthorized Git operations.
- No credential exposure.
- No fabricated outputs or substituted mock judgments.
- No weakening of mandatory course requirements.

## Verification

**28 December 2026 · Phase 1 PARTIAL.** The owner committed the plan above at
`17d07170d9fdb051681d7a65a29e185c387fe983`. The initial working tree was
clean. OpenCode performed the work below in the working tree. No Git writes,
release, deployment or Phase 2 work. Codex and Antigravity built the earlier
implementation. Preserve the [prior audit](../audit/AUDIT_INDEX.md).

### Context and decisions

The owner confirmed the two-version amendment as the only case-pack change.
Checked the [specification](../../SPECIFICATION.md), [operating context](../../AGENTS.md),
[handoff](../SESSION_HANDOFF.md), [contract](../../contracts/API_CONTRACT.md),
[traceability](../verification/TRACEABILITY.md), QA and audit records, authorized
originals, and relevant private Sessions 1–9 slides and notes using the
[source map](06-agent-reliability.md#source-and-acceptance-decisions).
Session 4's six checks and the student’s responsibility for the decision
guide the [course assessment](../COURSE_COMPLIANCE.md). The deadline is
29 December 2026, 23:55 India time.

Reopened the [Iteration 05](05-live-tribunal.md) failure privately and checked
its eight candidate records, five reviews, usage and controls. Jon's failed
marker repair inherited a previous semantic failure despite no second review;
Tyrion's shortened marker blocked both reviews. Daenerys's interpretation
needed labelling; Grey Worm left proposed alternatives unanalyzed. All 13
calls were metered ($0.168102, excluded from this phase). Iteration 06
separated review status by attempt and introduced admission pointers.
Actual text still needed checking.

### Execution and corrective work

1. Verified pricing, routing, provider schemas and output controls. Reproduced
   meaningless judge answers offline. Tightened placeholder checks and prompts.
   **V1 start 1** stopped on a human referral. A reviewer response ran out of
   tokens, and the reviewer missed an invalid prose citation.
2. Added source guidance, prose ID and concession checks, reviewer reasoning
   control and waiting for pending cost reservations. **V1 start 2** completed.
   **V2 start 1** used matching initial advocate prompts and stopped after
   three failures. This is the closest live comparison.
3. Required model-written admission paragraphs and claim-specific citations.
   Added targeted checks for three V1 judicial errors. Probed the new schemas
   and reasoning controls. **V2 start 2** failed after Grey Worm's two repairs.
   No judge request was made for V2.
4. Rechecked preserved outputs offline. Added targeted commander, prisoner,
   position and forecast diagnostics, role reminders, local schema validation
   for provider JSON and private invalid-response preservation. Tested negated
   statements to guard against false alarms. No new live start. The final
   implementation has **offline** verification only.

### Outcome and next decision

See the [live verification report](../verification/ITERATION_07_LIVE_VERIFICATION.md)
for the four run IDs, 14 role outcomes, separate judicial summaries, R01–R44,
D1–D6, tests and limitations. All 82 paid requests reconciled to **$0.578839115**.
Both start limits are exhausted. No replacement model, extra content repair,
peer substitution or constructed panel. A successful end-to-end V2 result,
independent review of V1 and matched final-code verification remain outstanding.
The owner must authorize any future work with a new committed plan and limits.
