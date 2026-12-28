# Iteration 08 — Live reliability and dual-version completion

## Intent

Resolve substantive reasoning defects identified during
Iteration 07 and establish successful execution of both
required Tribunal versions under equivalent conditions.

## Previous evidence

- Version 1 completed with seven accepted participants.
- Subsequent inspection identified reasoning defects.
- Version 2 accepted three advocates but Grey Worm failed.
- Semantic evaluation missed substantive errors.
- Latest offline suite reported 245 passing tests.

## Planned work

1. Reproduce historical reasoning failures offline.
2. Verify the latest corrective implementation.
3. Improve evidence attribution and role adherence.
4. Improve semantic evaluation and targeted repairs.
5. Evaluate Grey Worm model compatibility and reliability.
6. Freeze common execution conditions.
7. Execute both versions using the same implementation.
8. Verify real judgments and application integration.
9. Record outcomes, expenditure and residual risks.

## Execution controls

- Remaining key allowance at last check: USD 4.2512.
- Maximum additional expenditure: USD 1.50.
- Maximum two complete execution starts per version.
- Additional targeted diagnostic requests within the
  same overall spending limit.
- Preserve all existing mandatory requirements.
- No automatic approval of rejected candidates.
- No fabricated or substituted judgments.
- No deployment or Git writes by the agent.

## Acceptance criteria

- Four accepted advocates per version.
- Three independent genuine judgments per version.
- One participant model in Version 1.
- Seven distinct participant models in Version 2.
- Equivalent common execution conditions.
- Verified handling of previous reasoning defects.
- Independent assessment of generated outputs.
- Accurate expenditure and remaining-risk reporting.

## Verification

**28 December 2026 · Phase 1B PARTIAL.** Owner-prepared baseline
`f18175a990e2a9ed83d717780f4c8314fb5432c3` included this plan. Initial
`git status --short` was empty. OpenCode performed the subsequent work
locally. No Git writes, agent delegation, public release or deployment.

### Sources and verification sequence

Read the [specification](../../SPECIFICATION.md), [working context](../../AGENTS.md),
[handoff](../SESSION_HANDOFF.md), [contract](../../contracts/API_CONTRACT.md),
[prior plan](07-live-functional-completion.md), [live report](../verification/ITERATION_07_LIVE_VERIFICATION.md),
[rubric](../verification/SEMANTIC_RUBRIC.md), [calibration](../verification/EVALUATOR_CALIBRATION.md),
[traceability](../verification/TRACEABILITY.md), [audit index](../audit/AUDIT_INDEX.md),
README, original private pack and relevant Sessions 1–9 slides and notes.
No CLAUDE.md was present. Session 4 slides 7–8 and 13 guide the outputs and
audit trail; Sessions 6–9 guide context isolation, distinct verification of
reasoning and software, evidence review and security. See the earlier
[source map](06-agent-reliability.md#source-and-acceptance-decisions).

1. Reopened the original Iteration 07 records, reproduced the last validators'
   findings and compared evaluator responses with candidate prose. Kept the
   original records unchanged. Added evidence boundaries, separate option
   coverage, judicial speaker responses, structured review and scoped repairs.
2. The corrected production prompt still yielded material attribution errors
   on GPT-4.1 Nano. Used the authorized one-role replacement, GPT-6 Luna,
   after catalog inspection and a successful diagnostic. Calibration exposed
   reviewer misses; added four mandatory checks. Eight diagnostic calls total.
3. First freeze: V2 reached every judge, retained Kant and Mill, and rejected
   Arendt after copied guidance and empty answers. Reproduced the defect,
   separated assessment and basis, removed answer-like hints and constrained
   grouped options. Ran regressions and froze the second implementation.
4. Second freeze: V2 retained two judgments. Arendt stopped on a human referral.
   Verified the referral offline. V1 then completed independently on the same
   implementation. No V1 repeat; no remaining V2 starts. No complete matched
   panel comparison. Seven accepted reports across three runs remain separate.
5. Offline follow-up caught ID-only bases and further forecast errors, and
   bound model-written counterfactuals to individual alternatives. These edits
   postdate the live results. Do not infer live reliability from fixtures.

The [verification report](../verification/ITERATION_08_VERIFICATION.md) records
the failure matrix, two freezes, 64 requests, **$0.643738080** spent, individual
outcomes, requirement findings, tests and remaining risks. Deadline:
**29 December 2026, 23:55 IST**. Human review and a fresh authorization are
needed before further live work. The earlier implementation is credited to
Codex and Antigravity.
