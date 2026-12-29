# Engineering audit index

**Reader:** course reviewer or incoming maintainer · **Current through:** Iteration 16. Start with the [project purpose and demonstration](../../README.md), [course compliance](../COURSE_COMPLIANCE.md) and [open findings](../verification/TRACEABILITY.md). Historical statuses refer to the checks available when written.

## Revisions after the Iteration 03 snapshot

| Revision | Work and evidence |
|---|---|
| `4bce922` | [Iteration 03](../iterations/03-result-integrity.md) corrections and verification committed. |
| `820c329` → `2ce75fe` | [Iteration 04](../iterations/04-live-api-verification.md) two small live structured-output checks passed. |
| `62f360a` → `a1202b5` → `6f8434f` | [Iteration 05](../iterations/05-live-tribunal.md) plan, budget controls and first live failure. No judge calls. |
| `6f8434f` → `b5fdb0f` → `6890151` | Owner's [Iteration 06 plan](../iterations/06-agent-reliability.md), dual-version implementation, routing and [offline evidence](../iterations/06-agent-reliability.md#reproducible-checks). |
| `17d0717` → `7704274` | [Iteration 07 intent and plan](../iterations/07-live-functional-completion.md), [execution and decisions](../iterations/07-live-functional-completion.md#execution-and-corrective-work) and [live verification](../verification/ITERATION_07_LIVE_VERIFICATION.md). Phase 1 PARTIAL. |
| `f18175a` → `4a61990` | [Iteration 08 intent and committed plan](../iterations/08-live-reliability-completion.md), [specification](../../SPECIFICATION.md), [context](../../AGENTS.md), [execution](../iterations/08-live-reliability-completion.md#sources-and-verification-sequence), [verification and freezes](../verification/ITERATION_08_VERIFICATION.md), [handoff](../SESSION_HANDOFF.md). Phase 1B PARTIAL. |
| `46050de` → `fb0d51e` | [Intent and plan](../iterations/09-functional-reliability.md), [specification](../../SPECIFICATION.md), [context](../../AGENTS.md), [execution](../iterations/09-functional-reliability.md#execution-record--28-december-2026), [verification](../verification/ITERATION_09_VERIFICATION.md), [calibration](../verification/EVALUATOR_CALIBRATION.md), [handoff](../SESSION_HANDOFF.md). Both local panels completed; substantive acceptance remains open. Final corrections verified offline. |
| `f559358` → `7377e87` | [Owner intent and plan](../iterations/10-product-release-readiness.md) → [specification](../../SPECIFICATION.md) → [working context](../../AGENTS.md) → [execution decisions](../iterations/10-product-release-readiness.md#execution-record) → [verification](../verification/ITERATION_10_VERIFICATION.md) → [handoff](../SESSION_HANDOFF.md). OpenCode: four sections, receipt and hosting controls, isolated installation, browser checks, two completed panels, one failed start and five reviewer probes. No release. |
| `ba07f5a` → `b1c63c4` | [Owner plan](../iterations/11-final-release.md) → [specification](../../SPECIFICATION.md) → [working context](../../AGENTS.md) → [execution and offline verification](../iterations/11-final-release.md#execution-and-verification--29-december-2026) → [handoff](../SESSION_HANDOFF.md). OpenCode tightened evidence and review boundaries, replayed recorded contradictions, measured smaller prompts and verified updated navigation. No new live results or release. |
| `33c8467` → `5d6b51b` | [Owner plan](../iterations/12-deployment-and-acceptance.md) → [specification](../../SPECIFICATION.md#operations-and-release) → [working context](../../AGENTS.md) → [Render startup](../../src/hosted.py) → [acceptance and comparison](../verification/ITERATION_12_VERIFICATION.md) → [handoff](../SESSION_HANDOFF.md). OpenCode verified local operation and existing public source access. |
| `56d4d06` → `514c012` | [Owner plan](../iterations/13-submission-readiness.md) → [course requirements](../COURSE_COMPLIANCE.md) → [root context](../../AGENTS.md) → [reviewer workflow](../../README.md#quick-start) → [release checks](../iterations/13-submission-readiness.md#execution-and-verification) → [handoff](../SESSION_HANDOFF.md). |
| `fee209a` → `ad68b9a` | [Owner plan](../iterations/14-protected-live-execution.md) → [snapshot and mocked-live verification](../iterations/14-protected-live-execution.md#execution-and-verification). No provider calls or deployment by the agent. |
| `1bf119d` → `53a7cb7` | [Owner plan](../iterations/15-final-usability-and-live-fix.md) → [permission diagnosis and checks](../iterations/15-final-usability-and-live-fix.md#execution-and-diagnosis) → [reviewer workflow](../USER_GUIDE.md). |
| `443e94b` → working tree | [Owner plan and verification](../iterations/16-credit-compatibility.md) → [hosted credit policy](../DEPLOYMENT.md#protected-instructor-live-access) → [handoff](../SESSION_HANDOFF.md). Owner supplied the failed endpoint; agent verified the compatibility update offline. |

The original ledger and workflow table below describe the earlier review.

## Seven-stage workflow

| Stage | Where to inspect | What the evidence establishes |
|---|---|---|
| 1. Intent | [Project purpose](../../README.md), [Iteration 01](../iterations/01-opencode-audit.md), [Iteration 02](../iterations/02-specification.md), [Iteration 03](../iterations/03-result-integrity.md) | Student retains the decision; scope of each OpenCode turn |
| 2. Specification | [Requirements](../../SPECIFICATION.md), [case rubric](../verification/SEMANTIC_RUBRIC.md), [API contract](../../contracts/API_CONTRACT.md) | Course criteria, case rules, project decisions and testable targets |
| 3. Context | [Agent instructions](../../AGENTS.md), [handoff](../SESSION_HANDOFF.md), [architecture](../architecture/OVERVIEW.md), [asset policy](../architecture/ASSET_DISTRIBUTION.md) | Ownership, operating boundaries, private dependencies and open risks |
| 4. Plan | Iteration 01 `6d7a814`; Iteration 02 `a72aeab`; Iteration 03 `5d8e30b` | Genuine pre-execution records |
| 5. Execution | [Earlier engineering decisions](../decisions/ARCHITECTURAL_DECISIONS.md), [initial OpenCode audit](OPENCODE_INITIAL_AUDIT.md), [specification](../iterations/02-specification.md), [result integrity](../iterations/03-result-integrity.md) | Earlier rationale is retrospective; Iteration 03 includes authorized backend and frontend changes |
| 6. Verification | [Requirement checks](../verification/TRACEABILITY.md), dated reports below, [P1–P8](OPENCODE_INITIAL_AUDIT.md), [Iteration 03 tests](../verification/ITERATION_03_VERIFICATION.md) | Offline scope, contrary examples, unresolved checks and remaining limitations |
| 7. Audit trail | Revision ledger below and [current handoff](../SESSION_HANDOFF.md) | Decisions, outcomes and follow-up across turns, including missing historical detail |

## Local revision ledger

Read-only inspection on `main` found these six commits in chronological order. The Iteration 03 worktree started clean at `5d8e30bf8589841da2f534dba8abf078e3a08c63`. Path-specific history confirmed the pre-run plan. No remote or public access was tested.

| Revision | Attribution and record | Scope limit |
|---|---|---|
| `89e9c2d` | Earlier Codex and Antigravity baseline. Both `AGENTS.md` and `SPECIFICATION.md` trace to this revision. See [retrospective](2026-12-18-retrospective.md). | One baseline commit cannot recover all earlier agent interactions. |
| `6d7a814` | [OpenCode transition and Iteration 01 plan](../iterations/01-opencode-audit.md) | Planning record; no attribution of earlier implementation to OpenCode. |
| `fd0c9e4` | [Independent OpenCode audit](OPENCODE_INITIAL_AUDIT.md) and [Iteration 01 results](../iterations/01-opencode-audit.md) | Git inspection was excluded from that audit; this ledger adds later evidence. |
| `a72aeab` | [Iteration 02 plan](../iterations/02-specification.md) | Precedes the documentation changes. |
| `9b9a6ff` | Iteration 02 specification, context and rubric refinement | Recorded after the documentation turn. |
| `5d8e30b` | [Iteration 03 plan](../iterations/03-result-integrity.md) | Implementation, new tests and verification are subsequent working-tree edits. No completion revision claimed. |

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

## Historical limits at Iteration 03

The [Iteration 01 probes](OPENCODE_INITIAL_AUDIT.md) remain the historical baseline. [Iteration 03 verification](../verification/ITERATION_03_VERIFICATION.md) records failing regressions, corrections and Windows recovery checks for D5/E9/E10/E12. E13 remains unverified: no trace identifies the original intermittent trigger. P2, P7 and P8 cover open semantic, portability and profile defects. Release evidence remains outstanding.

Keep the real next pre-run plan revision, regression results and remaining failures with the next turn. At release record authorization, rights review, tested revision, both URLs and independent access results here. Keep credentials, private course sources and raw runs out of public evidence.
