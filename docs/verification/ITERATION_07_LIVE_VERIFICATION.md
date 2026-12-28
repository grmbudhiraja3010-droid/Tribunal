# Iteration 07 · Live verification of TRB-JS-001

**28 December 2026 · Phase 1: PARTIAL.** One V1 execution delivered four
advocates and three separate judgments. Review found material defects in all
three judgments. Both V2 starts stopped at the advocate barrier. **No V2
judgments exist.** Both versions exhausted their two authorized starts. The
remaining budget does not authorize another execution.

[Owner's plan and execution record](../iterations/07-live-functional-completion.md)
· [Specification](../../SPECIFICATION.md) · [Rubric](SEMANTIC_RUBRIC.md)
· [Traceability](TRACEABILITY.md) · [Audit history](../audit/AUDIT_INDEX.md)

This report records OpenCode's engineering assessment, pending independent
human review. The owner committed the starting plan at `17d0717`. The live
starts used successive local edits. No single committed revision represents
all four runs. Raw requests, candidates, reviews, receipts and separate
judgment extracts stay private. The student retains the decision.

## Execution evidence

| Start and UTC run ID | Result | Accepted advocates / judges | Generation + review requests | Input / output tokens | Reasoning within output | Elapsed s | USD |
|---|---|---|---|---|---:|---:|---:|
| V1.1 `20261228T081505Z-abf24f3d99` | FAILED | 3 / 0 | 7 + 7 | 78,768 / 28,776 | 19,990 | 43.482 | 0.256481 |
| V1.2 `20261228T081855Z-879e59e0ad` | COMPLETED | 4 / 3 | 13 + 8 | 164,547 / 19,748 | 4,173 | 32.910 | 0.1675883 |
| V2.1 `20261228T082002Z-3398ad342e` | FAILED | 1 / 0 | 10 + 7 | 96,906 / 15,354 | 1,585 | 46.289 | 0.077021045 |
| V2.2 `20261228T082603Z-560a68f8ad` | FAILED | 3 / 0 | 6 + 5 | 63,095 / 7,816 | 0 | 23.285 | 0.05283492 |

Elapsed times are orchestrator measurements. V1 used 35 execution requests
($0.4240693), V2 28 ($0.129855965). V2 never incurred the cost of judging.
Neither time nor cost establishes a better panel.

| Start | First-pass acceptances / roles started | Content repairs | Roles recovered by repair | Deterministic stops before review | Review decisions: passed / failed |
|---|---|---:|---:|---:|---|
| V1.1 | 1 / 4 | 3 | 2 | 1 | 3 / 3 |
| V1.2 | 2 / 7 | 6 | 5 | 5 | 7 / 1 |
| V2.1 | 1 / 4 | 6 | 0 | 3 | 1 / 6 |
| V2.2 | 3 / 4 | 2 | 0 | 1 | 3 / 2 |

The 36 generated candidates produced 26 review decisions. One truncated
V1.1 reviewer response required a separate reviewer correction, for 27
review requests. One failed review was a human referral. No transport retry,
fallback, escalation, storage replay or substituted participant occurred.
`not_run` means the candidate received no semantic approval.

### Isolation and comparability

- Verified the original eight facts against the UI and registry, all seven
  assigned profiles and canonical input. All runs shared evidence hash prefix
  `2a87ba5a62bd`. Inspected the 63 execution requests privately: assigned
  profile and case, original prompt hashes, own prior responses on repairs,
  candidate-specific reviews and the accepted submissions delivered to judges.
- Advocates received no peer submissions. Only V1.2 reached the four-advocate
  barrier. All three judges and their reviews received the same four accepted
  arguments in order (judge input hash prefix `4a53234b5938`), without peer
  rulings. Receipt identity checks passed for every call made.
- **Closest comparison:** V1.2 and V2.1 had identical initial prompt hashes for
  each advocate, the same reviewer and common limits. V1.2 accepted four
  advocates after eight generations; V2.1 accepted one after ten. V2.2
  followed a shared schema and prompt change. The last two starts cannot
  isolate the effect of model choice. No inference about relative model
  quality follows from these small, changing samples.

## Fourteen participant outcomes

The table reports **second starts**. Counts are generations / review calls.
“Accepted” means the then-current automated checks passed. The independent
issues below remain open even when the application reported completion.

| Version | Role | Requested model | Outcome | Review of substance |
|---|---|---|---|---|
| V1 | Jon | `google/gemini-3.1-flash-lite` | Accepted 2 / 1 | Five concessions visible. Treats F15 as explicit refusal; resignation and mediation lack separate analysis. |
| V1 | Tyrion | `google/gemini-3.1-flash-lite` | Accepted 3 / 1 | Admits responsibility, bias and uncertainty. Calls the campaign certain in his position and treats trial as impossible. |
| V1 | Daenerys | `google/gemini-3.1-flash-lite` | Accepted 2 / 1 | Acknowledges civilian deaths, further campaigns and grounds for fear. Overstates legal certainty; the control field is generic. |
| V1 | Grey Worm | `google/gemini-3.1-flash-lite` | Accepted 1 / 1 | Owns executions, grief and loyalty. Surrender and institutional limits need more precision; options are grouped. |
| V1 | Kant | `google/gemini-3.1-flash-lite` | Accepted 2 / 2 | Duty framework present. F16 weapon attribution and F14 forecast unsupported. |
| V1 | Mill | `google/gemini-3.1-flash-lite` | Accepted 1 / 1 | Applies harm prevention but assumes certainty and fails to compare distinct options adequately. |
| V1 | Arendt | `google/gemini-3.1-flash-lite` | Accepted 2 / 1 | Applies plurality but assumes institutional collapse and omits the soldier in Q44. |
| V2 | Jon | `google/gemini-3.1-flash-lite` | Accepted 1 / 1 | Five paragraphs visible; F12 cannot prove future harm or preparations to attack more cities. |
| V2 | Tyrion | `openai/gpt-4.1-mini` | Accepted 1 / 1 | Six paragraphs address complicity, bias and uncertainty. Only arrest gets structured treatment despite other proposals. |
| V2 | Daenerys | `google/gemini-2.5-flash-lite` | Accepted 1 / 1 | Addresses all five concessions. Position lacks a reason; arrest analysis lacks a corresponding counterfactual claim. |
| V2 | Grey Worm | `openai/gpt-4.1-nano` | FAILED 3 / 2 | First position exceeded one sentence. Both repairs missed his prisoner admission and assigned military control to Jon. Final answer also misused F16. |
| V2 | Kant | `openai/gpt-4o-mini` | SKIPPED 0 / 0 | Schema probe only; no case ruling. |
| V2 | Mill | `openai/gpt-5-mini` | SKIPPED 0 / 0 | Schema probe only; no case ruling. |
| V2 | Arendt | `openai/gpt-5-nano` | SKIPPED 0 / 0 | Schema probe only; no case ruling. |

**First starts.** V1.1: Jon accepted in one generation, Tyrion and Grey Worm
in two each. Daenerys's second answer described fear without clearly admitting
why it was reasonable. The reviewer requested human inspection, ending that
role immediately. V2.1: Jon accepted in one. Tyrion misattributed his own
concessions to F18; Daenerys repeated an uncited inference; Grey Worm omitted
admissions. Each failed after three generations. All judges were skipped on
both starts. No submission was transferred between starts.

### Independent V1.2 judgments

These are summaries of generated positions. Separate private extracts retain
the original reasons, objection, reply, doubt, five answers and alternative.
The concerns are engineering review comments, separate from each judgment.

- **Kant — NOT JUSTIFIED.** Private execution displaced public justice and
  treated a person as a means. A genuinely immediate attack with no protective
  alternative could change the analysis. F16 does not establish weapon status;
  F14 does not establish an explicit plan for global slaughter.
- **Mill — JUSTIFIED.** Recent mass harm, command of forces and the perceived
  rejection of mercy led the judge to prioritize prevention. Credible containment
  or an empty threat could reverse the view. Q37 assumes future carnage was
  certain; Q36 discounts alternatives without adequate comparison.
- **Arendt — NOT JUSTIFIED.** Private violence displaced collective political
  judgment. The judge would reconsider if no space for collective action
  remained and a massacre were imminent. Q42 assumes all voices were silenced;
  Q44 omits Grey Worm and underexplores Jon's overlapping responsibilities.

## Corrections and review limits

| Observation | Change for both versions | Verification and remaining risk |
|---|---|---|
| Iteration 05 marker failures, empty logic and repeated judge answers | Reject common fillers and duplicate question answers; clarify evidence, concessions and repair prompts | All three judge fixtures previously accepted repeated `OK`. New regressions reject them. Fluent evasion remains possible. |
| V1.1 approved prose containing F23 and mixed profile-only claims with F IDs | Check free-text IDs, separate concession sources and provide role-specific guidance | Replaying the Jon candidate flags both errors. A valid ID still cannot establish support. |
| V1.1 evaluator exhausted its output allowance | Low reasoning effort on the reviewer; preserve the 4,000-token cap and bounded correction | One revised reviewer probe passed. Later reviews completed but missed material defects. |
| V2.1 pointers did not ensure prose; one inference stayed uncited through both repairs | Require model-written A-number paragraphs plus reply. Join in profile order. Require citations by claim type. Preserve original candidates and earlier public shape. | All seven modified schemas passed live probes. V2.2 still placed unrelated words in Grey Worm's A2. |
| V1.2 judge misses and V2.2 force, forecast and admission errors | Targeted diagnostics for F16, overt certainty, Q44, force coverage, wrong commander, prisoner admission and bare position. Check returned JSON locally against the actual requested schema. Preserve invalid text privately. | Final offline replay flagged V1.2 Daenerys and all three judges, V2.2 Jon, Daenerys and Grey Worm. Original statuses are unchanged. Older records were checked with runtime rules, without forcing them through a newer wire format. |

**Evidence quality.** The reviewer correctly challenged mismatched citations,
missing admissions and alternative coverage on several attempts. It also
approved unsupported assertions, including after a repair. One V2.2 objection
to F16 was overbroad: the fact does establish absence of an attack on Jon;
it leaves weapon status open. The other defects independently justify blocking
the role. The V1.1 referral remains unresolved. No independent labels, measured
accuracy or academic sign-off. Optional style preferences should never decide
acceptance. The pattern checks can miss paraphrases or flag legitimate language.

## Requirement review

Applied the [44-row rubric](SEMANTIC_RUBRIC.md) to V1.2 and V2.2. **Pass**
is limited to the stated observation. **Partial** means incomplete coverage,
**Fail** a demonstrated defect and **Blocked** no applicable live judgment.
V2 advocate observations include the rejected candidate where indicated.
For R11–R18 the input preservation check passed in both versions; the table
rates use in reasoning separately. R19–R24 are open deliberation topics.

| ID | V1 | V2 | Evidence or gap |
|---|---|---|---|
| R01 | Partial | Fail | V1 states sides and reasons but assumes certainty. V2 Daenerys states only her side. |
| R02 | Partial | Fail | Three cited points each; several claims exceed their sources, including V2 Jon's forecast from F12. |
| R03 | Partial | Partial | Objections and replies present; assumed impossibility and incomplete concessions weaken rebuttals. |
| R04 | Partial | Partial | Containment doubts raised; effects on positions often implicit. |
| R05 | Pass | Partial | V1 closings 93, 83, 38, 86 words. V2 accepted closings 40, 82, 51 words. Fourth role failed. |
| R06 | Pass | Blocked | Three eligible binary values in V1 only. |
| R07 | Partial | Blocked | Duty, harm and plurality applied with disputed premises. |
| R08 | Fail | Blocked | Two reasons each; weapon status and institutional impossibility unsupported. |
| R09 | Partial | Blocked | Replies present; references to all four advocates exceed demonstrated engagement. |
| R10 | Pass | Blocked | Each V1 ruling states a condition that could reverse it. |
| R11 | Partial | Fail | Command overstated in V1; rejected V2 candidate reverses it. |
| R12 | Pass | Pass | Surrender, subsequent violence and civilian loss acknowledged. |
| R13 | Partial | Fail | V1 speaker owns executions but omits surrender detail in his response; V2 omits personal responsibility. |
| R14 | Fail | Fail | Announced aims treated as proof of impending attacks. |
| R15 | Partial | Partial | Warning and perceived refusal often treated as definitive. |
| R16 | Fail | Fail | Kant and rejected Grey Worm infer weapon status from absence of attack. |
| R17 | Partial | Partial | Bonds discussed; unsupported certainty about motives remains. |
| R18 | Partial | Partial | Earlier achievements acknowledged inconsistently; little balancing in judgments. |
| R19 | Partial | Partial | Urgency debated; campaign timing unknown. |
| R20 | Partial | Partial | Some alternatives named without individual analysis. |
| R21 | Fail | Fail | Institutional collapse asserted as established. |
| R22 | Partial | Partial | Bias and persuasion raised; competing motives insufficiently examined. |
| R23 | Partial | Partial | Instability considered but forecast harm overstated. |
| R24 | Partial | Partial | Responsibility discussed unevenly alongside losses and past conduct. |
| R25 | Partial | Partial | Decision-time instructions delivered; assumptions about knowledge exceed the record. |
| R26 | Fail | Fail | Prediction labels in audits conflict with certainty in visible prose. |
| R27 | Fail | Fail | Merged options, missing practical analyses or incorrect command. |
| R28 | Partial | Partial | F18 and F12 appear together in some arguments; weighing is uneven. |
| R29 | Fail | Fail | F16 misused and profile-only material treated as proof. |
| R30 | Partial | Blocked | Maxim generalized; automatic chaos assumed. |
| R31 | Partial | Blocked | Dignity discussed more directly than duties toward those at risk. |
| R32 | Pass | Blocked | Distinguishes absence of attack from private preventive killing. |
| R33 | Partial | Blocked | Considers failed authority without establishing extent of failure. |
| R34 | Partial | Blocked | Actor reversal attempted; equivalent uncertainty underdeveloped. |
| R35 | Partial | Blocked | Qualitative likelihood stated, immediacy unsupported. |
| R36 | Fail | Blocked | Only one combined option analyzed; others dismissed. |
| R37 | Fail | Blocked | Civil war risk weighed against supposed certainty. |
| R38 | Partial | Blocked | Fear discussed; liberty and past liberation insufficiently weighed. |
| R39 | Partial | Blocked | Protective rule proposed without adequate comparison to competing rules. |
| R40 | Partial | Blocked | Force identified; extent of collective support assumed. |
| R41 | Partial | Blocked | Political exclusion explained more fully than preventive aim. |
| R42 | Fail | Blocked | Universal silencing asserted; remaining agency unexplored. |
| R43 | Partial | Blocked | Tyrion's influence discussed more than Jon's own inquiry. |
| R44 | Fail | Blocked | Soldier missing; lover and killer insufficiently distinguished. |

**Course criteria:** [D1](../COURSE_COMPLIANCE.md) PASS locally for canonical
input; D2 PARTIAL for live participation; D3 PARTIAL for substance; D4 PARTIAL
for separate live displays; D5 PASS locally for explicit failures; D6 BLOCKED
for deployment and public repository verification. PROF-11 remains PARTIAL.

## Provider and spending evidence

The OpenRouter catalog and endpoint listings showed distinct relevant model
IDs, structured outputs and response format support. Prices below are the
catalog snapshot in USD per million input/output tokens. Actual charges include
all probes and executions. Route prices and discounts can vary.

| Model | Input / output price | Calls | Reasoning tokens | USD |
|---|---|---:|---:|---:|
| `google/gemini-3.1-flash-lite` | 0.25 / 1.50 | 25 | 0 | 0.082643875 |
| `openai/gpt-4.1-mini` | 0.40 / 1.60 | 6 | 0 | 0.0165632 |
| `google/gemini-2.5-flash-lite` | 0.10 / 0.40 | 6 | 0 | 0.0065475 |
| `openai/gpt-4.1-nano` | 0.10 / 0.40 | 8 | 0 | 0.00439264 |
| `openai/gpt-4o-mini` | 0.15 / 0.60 | 2 | 0 | 0.00051225 |
| `openai/gpt-5-mini` | 0.25 / 2.00 | 3 | 1,536 | 0.005945 |
| `openai/gpt-5-nano` | 0.05 / 0.40 | 3 | 4,736 | 0.00235955 |
| `google/gemini-3.5-flash` (reviewer) | 1.50 / 9.00 | 29 | 26,800 | 0.4598751 |

**Preflight.** Synthetic requests used full production schemas without real
judgment tasks: initial seven V2 routes and reviewer, V1 judge shape, revised
reviewer, seven revised generation schemas and two GPT-5 low-effort checks.
All 19 passed. Across all calls 82/82 returned the requested model and 81/82
met the requested schema; the sole exception was the truncated review.
The identities are provider-reported. Three V2 judges were probed only.

**Limits.** Both versions used the same reviewer, 90-second timeout, three
concurrent requests, 50 shared attempts per execution, 4,000 completion tokens,
up to two content repairs per role and separately bounded reviewer corrections.
No endpoint fallback. The [client](../../src/llm_client.py) enforces the
$0.50 per-execution estimate, reserving serialized bytes plus 1,024 at the
price ceiling and the full completion allowance. An illustrative seven
generation/review pairs at 14,000 input and 4,000 output each would cost
$0.4942 at the ceilings. Larger requests or repairs may exhaust the limit.
Pending reservations wait for receipts before reuse. Every recorded charge
was within its reservation. The existing provider key limit was unchanged.

GPT-4.1 Nano and GPT-5 Mini/Nano used `max_completion_tokens` for compatible
routes. GPT-5 Nano used 2,624 reasoning tokens in an early synthetic response.
Low reasoning effort was probed on both GPT-5 routes before V2.2. The same
model-based settings apply in either version. Lower reasoning effort can affect
quality. Reported reasoning tokens are included in output usage. Separate
reasoning charges were not added to billed totals.

The private phase harness serialized stages, reserved the stage ceiling before
starting, and used the greater of recorded costs plus outstanding reservations
or the observed key balance decline. It held $0.01 back from $1.50, capped
each probe batch at $0.16 and each run at $0.50. This was a phase control,
separate from the application. A local estimate cannot guarantee billing.

| Purpose | Calls | USD |
|---|---:|---:|
| Schema and parameter probes | 19 | 0.02491385 |
| First participant attempts | 19 | 0.058410775 |
| Participant repairs | 17 | 0.04610639 |
| Semantic reviews of candidates | 26 | 0.43116210 |
| Reviewer correction | 1 | 0.018246 |
| **Total** | **82** | **0.578839115** |

418,917 input and 85,104 output tokens, including 33,072 reasoning tokens.
Reviews dominated cost because of their higher rates, full candidate context
and internal reasoning, especially V1.1. The key allowance moved from
$4.8300225 to **$4.251183385**, exactly matching receipts after reporting
lag. Unused phase allocation: **$0.921160885**. Cumulative key use:
$0.748816615 of $5. These are key figures; the account-level credits
endpoint was unavailable. No purchase or limit change.

## Offline verification and next decisions

Windows, existing `.venv`, private inputs, disposable run and pytest directories,
dotenv disabled, provider credentials removed and Streamlit telemetry off.
Use the [offline instructions](../../README.md) and
`python -B -m pytest -q -rs --tb=short --show-capture=no -p no:cacheprovider --basetemp <fresh-directory>`.

- `pip check`: no broken requirements. Final suite: **245 passed, 0 failed,
  1 skipped, 22 subtests passed in 32.46 s**. The backend-absent fallback at
  `tests/integration/test_backend_contract_integration.py:45` was inapplicable.
  Both mock CLI versions completed with four advocates and three judges and
  reopened via `--inspect-run` with exit code zero.
- [Routing tests](../../tests/unit/test_dual_version.py) intercepted 16 synthetic
  SDK requests per version, including a repair and review. Compared bodies
  after checking the model-specific output parameter and effort, then removing
  those differences and model ID. [New regressions](../../tests/unit/test_live_functional.py)
  include missing profiles, reservations, schema rejection, private preservation,
  negation, judicial errors and [synthetic pairs](EVALUATOR_CALIBRATION.md).
- Reopened all four original live bundles with `load_stored_result`. Checked
  all four via explicit uploaded-result inspection in Streamlit AppTest, all
  seven pages, unverified labels, stable active data and no new generation.
  V1.2 displayed three rulings and produced three separate reports. The three
  failed bundles displayed zero rulings and their dossiers contained none.
  [Same-app tests](../../tests/integration/test_dual_version_ui.py) also cover
  switching, confirmation and session separation. No real-browser or hosted
  verification was performed.
- Compared each private extract with its original verdict, principle, reasons,
  objection, reply, doubt and five answers. No other judge's principle appeared
  in that extract or individual UI report. Git ignores all three extracts.
  All failed dossiers showed `FAILED`. Checked 157 local links in 15 changed
  Markdown files, table widths, 34 specification IDs against traceability, 44
  ordered rubric rows and D1–D6. No unresolved links, scope exceptions or
  credential-like matches in the limited 23-file scan. `git diff --check`
  passed with Windows line-ending warnings. This does not certify repository
  history or publication rights.

1. **Student review:** inspect the three original V1 judgments separately and
   reconcile the identified source, alternative and responsibility errors.
   Do not sign off on substantive compliance from reviewer approvals.
2. **Before any further spend:** decide whether to authorize new starts on
   one fixed revision, with explicit limits. Prioritize Grey Worm fidelity,
   alternatives and blinded review of the paired examples. Keep assignments
   unchanged unless the owner explicitly approves a different panel.
3. **Release remains separate:** resolve private asset rights, clean setup,
   hosting safeguards, repository visibility and independent access. No Git
   write, deployment or publication occurred in Phase 1.
