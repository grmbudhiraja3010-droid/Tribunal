# Engineering audit index

**Reader:** course reviewer or incoming maintainer · **Current through:** Iteration 02, 20 December 2026. Start with the [project purpose and demonstration](../../README.md), [current compliance](../COURSE_COMPLIANCE.md) and [open findings](../verification/TRACEABILITY.md). Historical statuses refer to the checks available when written.

## Seven-stage workflow

| Stage | Where to inspect | What the evidence establishes |
|---|---|---|
| 1. Intent | [Project purpose](../../README.md), [Iteration 01](../iterations/01-opencode-audit.md), [Iteration 02](../iterations/02-specification.md) | Student retains the decision; scope of each OpenCode turn |
| 2. Specification | [Requirements](../../SPECIFICATION.md), [case rubric](../verification/SEMANTIC_RUBRIC.md), [API contract](../../contracts/API_CONTRACT.md) | Course criteria, case rules, project decisions and testable targets |
| 3. Context | [Agent instructions](../../AGENTS.md), [handoff](../SESSION_HANDOFF.md), [architecture](../architecture/OVERVIEW.md), [asset policy](../architecture/ASSET_DISTRIBUTION.md) | Ownership, operating boundaries, private dependencies and open risks |
| 4. Plan | Iteration 01 plan `6d7a814`; Iteration 02 plan `a72aeab` | Genuine pre-execution records for the two OpenCode turns |
| 5. Execution | [Earlier engineering decisions](../decisions/ARCHITECTURAL_DECISIONS.md), [initial OpenCode audit](OPENCODE_INITIAL_AUDIT.md), [Iteration 02 work](../iterations/02-specification.md) | Earlier rationale is retrospective; both OpenCode turns concerned review and documentation |
| 6. Verification | [Requirement checks](../verification/TRACEABILITY.md), dated reports below, [P1–P8](OPENCODE_INITIAL_AUDIT.md) | Offline scope, contrary examples, unresolved checks and remaining limitations |
| 7. Audit trail | Revision ledger below and [current handoff](../SESSION_HANDOFF.md) | Decisions, outcomes and follow-up across turns, including missing historical detail |

## Local revision ledger

Read-only inspection on `main` found these four commits in chronological order. `git log --oneline`, including path-limited checks, and `git ls-files` establish local history and tracked paths. `git rev-parse HEAD` returned `a72aeabda670342b1e860f1cbbe665919f6618d7`. The starting worktree was clean. No remote or public access was tested.

| Revision | Attribution and record | Scope limit |
|---|---|---|
| `89e9c2d` | Earlier Codex and Antigravity baseline. Both `AGENTS.md` and `SPECIFICATION.md` trace to this revision. See [retrospective](2026-12-18-retrospective.md). | One baseline commit cannot recover all earlier agent interactions. |
| `6d7a814` | [OpenCode transition and Iteration 01 plan](../iterations/01-opencode-audit.md) | Planning record; no attribution of earlier implementation to OpenCode. |
| `fd0c9e4` | [Independent OpenCode audit](OPENCODE_INITIAL_AUDIT.md) and [Iteration 01 results](../iterations/01-opencode-audit.md) | Git inspection was excluded from that audit; this ledger adds later evidence. |
| `a72aeab` | [Iteration 02 plan](../iterations/02-specification.md) | The current documentation edits and verification record are subsequent working-tree changes. No completion commit claimed. |

Local revision references are intentionally given as hashes. No public repository or deployment URL has been independently established. The earlier index-lock error and no-commit observations remain historical facts.

## Earlier agent work and verification

The student attributes the earlier development to Codex and Antigravity. The [retrospective](2026-12-18-retrospective.md) reconstructs backend, frontend and QA activity from available evidence. The [decision records](../decisions/ARCHITECTURAL_DECISIONS.md) label reconstructed rationale. Exact early prompts, timestamps, intermediate states and approvals remain unknown where absent. Dated records below are preserved as written.

| Recorded work | Verification and scope |
|---|---|
| [Session 4 requirements and backend](2026-12-18-session4-iteration.md) | [Session 4 checks](../verification/2026-12-18-session4.md), including early Git limitations |
| Antigravity frontend and independent QA | [QA report](../qa/QA_REPORT.md) and [design/usability report](../qa/DESIGN_SPEC_AND_USABILITY_REPORT.md); historical browser and fixture evidence |
| [QA remediation](2026-12-19-qa-remediation.md) | [Backend corrections and three failing assertions](../verification/2026-12-19-qa-remediation.md) |
| [Frontend review](2026-12-19-frontend-review.md) | [Five failing regressions](../verification/2026-12-19-frontend-review.md) |
| [Authorized frontend fixes](2026-12-19-frontend-fixes.md) | [Subsequent checks and intermittent Windows errors](../verification/2026-12-19-frontend-fixes.md) |

## Current limits and next evidence

The [Iteration 01 probes](OPENCODE_INITIAL_AUDIT.md) extend earlier coverage: P4 disproves universal failure visibility, P5 shows import inconsistencies and P6 reproduces a Windows write failure under a controlled lock. P2, P7 and P8 cover semantic, portability and profile defects. [Iteration 02](../iterations/02-specification.md) specifies how to verify corrections. No fixes or public release are evidenced by these documents.

Keep the real next pre-run plan revision, regression results and remaining failures with the next turn. At release record authorization, rights review, tested revision, both URLs and independent access results here. Keep credentials, private course sources and raw runs out of public evidence.
