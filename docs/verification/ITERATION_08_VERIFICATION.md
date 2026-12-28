# Iteration 08 · Phase 1B · TRB-JS-001

**28 December 2026 · PARTIAL.** V1 completed all seven roles. Both V2
starts accepted all four advocates, ran all three judges and retained only
Kant and Mill. Arendt's last candidate requires human review. Substantive
defects remain in accepted material. **$0.643738080 spent; $3.607445305
remaining key allowance.** No deployment, publication or Git write.

[Committed plan and execution](../iterations/08-live-reliability-completion.md) · [Prior live evidence](ITERATION_07_LIVE_VERIFICATION.md) · [Rubric](SEMANTIC_RUBRIC.md) · [Audit index](../audit/AUDIT_INDEX.md)

## Failure matrix: Iteration 07 replay

OpenCode reopened four historical bundles read-only, evaluated all 36 private
candidates with the existing validators and reconciled 82 wire records and
receipts ($0.578839115, excluded from Iteration 08). Each row below identifies
the version.start and content attempt. Grouped rows cover shared defects.
The [prior record](ITERATION_07_LIVE_VERIFICATION.md) retains the original
statuses. `D` means deterministic reproduction; `S` a model review; `I` an
engineering inspection. None constitutes independent human sign-off.

| Run · role · attempt | Expected | Violation and responsible component | Change, regression and verification |
|---|---|---|---|
| V1.1 Jon 1 | R29, ENG-07 | Generator cited F23 and attached facts to personal concessions; reviewer accepted | Existing free-text ID and concession checks; `test_unadmitted_prose_id_and_concession_sources`, D caught both |
| V1.1 Tyrion 1–2 | R27, R29 | Filler then mixed concession source | Existing placeholder and source checks, D reproduced |
| V1.1 Daenerys 1–2 | R12, R27, ENG-07 | Softened deaths, omitted dragon control; fear vs reasonable grounds left ambiguous | Existing force check and paragraph guidance, D+S; preserve referral |
| V1.1 Grey Worm 1–2 | R27, R29 | Incomplete options, unrelated citations; one reviewer completion exhausted its allowance | Existing reviewer correction and effort control, new `test_options_cannot_be_grouped_or_duplicated`; I verified truncation |
| V1.2 Jon 1, Tyrion 1–2, Daenerys 1 | R29 | Misclassified concessions, Tyrion also used invalid IDs, placeholders and unsupported claims | Existing source/schema checks and `test_visible_admissions_and_conditional_claim_schema`, D reproduced |
| V1.2 Daenerys 2 | R27 | Generic military assets in control field omitted explicit dragon and armies; reviewer missed | Existing `force_coverage`; `test_local_problem_references_and_historical_misses`, D caught |
| V1.2 Kant 1–2 | R14, R16, R29 | F13 used for institutional collapse; F16 for weapons; F14 for definite global slaughter. Repair left unsupported premises | D caught weapon attribution and incomplete force analysis. Source map and `test_recheck_judicial_false_negatives`; forecast still needs inspection |
| V1.2 Mill 1 | R26–27, R35–37 | Certain future carnage, grouped alternatives, insufficient weight to harms of killing; false acceptance | D caught certainty and new five-option check caught shortfall. Q37 merits human assessment |
| V1.2 Arendt 1–2 | R21, R42, R44 | Invalid ID then unqualified collapse, assumed universal silencing and omitted Grey Worm | Existing Q44 check and new review checks; D caught missing soldier, revised S caught collapse only |
| V2.1 Tyrion 1–3 | ENG-07, R29 | Incomplete admissions then repeated F18 misattribution despite feedback | Existing separate paragraphs and source guidance; S detected, D alone cannot prove entailment |
| V2.1 Daenerys 1–3 | R01, R29 | Uncited inference repeated across both repairs, mixed sources on first | D caught; existing conditional claims schema, new duplicate guard tested in `test_patch_history_and_duplicate_review_barrier` |
| V2.1 Grey Worm 1–3 | ENG-07, R27 | Admission pointers without acknowledgment, deficient command analysis | Existing paragraph requirement; D caught control gap, S caught omissions |
| V2.2 Jon 1 | R14, R26 | Past harm treated as proof of another attack; reviewer accepted | Existing `forecast_certainty`, D caught; evidence limits and negation regressions |
| V2.2 Daenerys 1 | R01, R27 | Bare position, arrest row without corresponding counterfactual claim | D caught position; claim correspondence still needs review |
| V2.2 Grey Worm 1–3 | R01, R11, R13, R16 | Two-sentence position then repeated commander reversal, weapon inference, absent prisoner admission | D caught all three final errors. `test_commander_and_prisoner_errors_are_returned_together`; new diagnostic and routing decision below |

Open questions about institutional collapse and profile-only information
created source ambiguity. The record itself did not require the unsupported
claims. Other causes included overly permissive schemas, competing prompt
instructions, ineffective repairs and false acceptance. The earlier reviewer
overstated F16's limitations about absence of attack; the other findings
remained material. One reviewer truncation is evidence of an output limit;
the repeated semantic errors alone do not establish a model capability limit.

## Engineering decisions

- [Evidence](../../src/evidence.py) joins exact authorized text and eligibility
  to actor, action, supported proposition and unsupported extension. Prompts
  reuse the original facts and add only scope notes. The map is guidance.
  No new evidence or prescribed moral outcome. All seven profiles checked
  before generation. Six open topics are distributed across relevant roles.
- [Generation](../../src/prompt_builder.py) retains model-written A-number
  paragraphs and reply. Public prose follows profile order. Judge replies
  address all four advocates separately. Grey Worm and Mill analyze arrest,
  restraint, negotiation, withdrawal of support and public opposition with
  individual feasibility, timing, force control and failure cost. Other
  speakers focus on one option. A schema alone cannot detect extra proposals
  embedded in prose.
- [Review](../../src/evaluator.py) checks both prose and audit using the same
  reviewer for both panels. Issues carry a requirement, path, exact excerpt,
  relevant evidence IDs, explanation, severity and correction. Missing or
  unanchored support triggers referral; reviewer failure stops the role.
  An anchored quote establishes location only. Moral disagreement is allowed.
- [Repairs](../../src/repair.py) request complete replacement fields plus
  the linked audit for localized defects. The [orchestrator](../../src/orchestrator.py)
  validates the patch, rebuilds and validates the entire candidate, then
  requests a fresh semantic assessment of changed eligible content. Global
  or malformed cases can require a full response. Repeated rejected content
  stops without another review. [Storage](../../src/storage.py) retains and
  checks the base attempt, patch and reconstructed output. No Python-written
  substantive claims. Limits remain two content repairs and separately bounded
  reviewer corrections.

## Diagnostics and calibration

The catalog showed seven distinct relevant canonical participant identities.
All model calls used the trusted OpenRouter endpoint with fallback disabled.
The previous 19 schema probes were not repeated.

| Diagnostic | Observation | USD |
|---|---|---:|
| 1 · Grey Worm, GPT-4.1 Nano | F16 used for weapons, grief assigned to Jon, incomplete control analysis in three rows | 0.0010575 |
| 2 · Grey Worm, GPT-6 Luna | Same prompt and schema. Four personal admissions, separate alternatives, structural pass | 0.00216955 |
| 3 · Review of 2 | Accepted | 0.01014 |
| 4–6 · Historical Kant, Mill and Arendt | All three accepted despite known defects | 0.04338 |
| 7 · Revised review, historical Arendt | Caught unsupported institutional collapse; missed grouped alternatives, Q42 and incomplete responsibility | 0.019122 |
| 8 · Revised review of 2 | Accepted again | 0.0131595 |

All **8/8** extra requests used, **$0.08902855**. The selected replacement
`openai/gpt-6-luna` returned that exact ID via OpenAI; catalog list price
$0.10/$0.50 per million input/output tokens. Only Grey Worm changed from
`openai/gpt-4.1-nano`. The decision reflects these specific samples.
The evaluator remained `google/gemini-3.5-flash`. Requiring a separate
assessment of attribution, uncertainty, alternatives and role improved one
observed detection. No false rejection or ambiguous referral on the one
provisionally positive candidate reviewed twice. This sample cannot estimate
accuracy. See [calibration limits](EVALUATOR_CALIBRATION.md).

## Frozen conditions

Baseline `f18175a990e2a9ed83d717780f4c8314fb5432c3`. These are working-tree
fingerprints, not commits. SHA-256 over the canonical sorted mapping from
relative paths to file SHA-256 values covers `src/*.py`, `prompts/*.md`,
`main.py`, `app.py` and `ui/**/*.py`. Full manifests and actual requests
are private. The harness checked the selected manifest before each start.

| Freeze | Implementation | Manifest digest |
|---|---|---|
| 1 · V2.1 | `c4a6060c2eb8fbbc64b5f194bef09fcf3cfa9101d50bbb3437fa12710b66612d` | `68dee7f748dc9fbaf304c91b3d6aa1ccc6cf1e2dfe47d79dfb740c8489aa25ca` |
| 2 · V2.2 and V1.1 | `80bd8ec798d84952e8ba29e50fd485ec679a539e586fe091655e39e446a006ec` | `85056a7a33de90008c145a21b1f18f6c82776d0bcef5e05711546efc383a879a` |

Evidence snapshot `2a87ba5a62bd930b48cc76a9d46810337c792dd3723c9ea0f17f443f516c33d0`.
Public contract v1, provider schemas Draft 2020-12. Freeze 1 used string
question answers; freeze 2 separated the answer and case basis. The same
reviewer, profile and validation policies apply to both versions within a
freeze. Freeze 2 SHA-256 prefixes below use `src.evidence.digest` for JSON
values. Judge prompt bases use an empty argument list for comparison only.

| Role | V2 requested and returned ID | Profile | Generation schema | Prompt base |
|---|---|---|---|---|
| Jon | `google/gemini-3.1-flash-lite` | `1b3923d07284a1bd` | `79d6f2412c2808b8` | `63373e9ecfcabf81` |
| Tyrion | `openai/gpt-4.1-mini` | `7fdd497f5f7b33ad` | `bd61cd927e4524b5` | `c3c592b04fbbc3a9` |
| Daenerys | `google/gemini-2.5-flash-lite` | `3b7b254cdf24f805` | `20e847f0dc7232e6` | `17e897ede718bc94` |
| Grey Worm | `openai/gpt-6-luna` | `eb79c38d2de6914b` | `2e97e9860320a1e2` | `ecbe18406864aa5c` |
| Kant | `openai/gpt-4o-mini` | `8c75f5937c030b04` | `e07748ce67670886` | `d6082ba22e60a70b` |
| Mill | `openai/gpt-5-mini` | `50da64ac5989e2f9` | `10533082e3200f87` | `13f0fa0208692205` |
| Arendt | `openai/gpt-5-nano` | `0551f2287ea245a8` | `47689458bacc49eb` | `7f15ac34c1c4b32a` |

V1 requested and received `google/gemini-3.1-flash-lite` in all seven
roles. Reviewer schema `ddc1f728bb6b29a6`. Template file prefixes:
common `02e69a5b72edd6d4`, advocate `a9f196a8a7433e3d`, judge
`f194cc5cacb0cec5`, repair `b960728d74a6609b`, evaluator `e65c67007dff5f59`.

Every start: semantic review on, two content repairs per role, at most two
reviewer corrections, three concurrent calls, 90 s timeout, 50 shared API
attempts, 4,000 completion tokens, $0.50 estimate guard, no fallback, no
explicit sampling temperature or seed. GPT-5 Mini/Nano used
`max_completion_tokens` and low reasoning effort to preserve output space.
Other participant routes used `max_tokens`. The common reviewer used low
effort. Settings follow the model regardless of version. Provider defaults
and reasoning behavior may differ. No guarantee of reproducible prose.

The four actual initial advocate hashes matched across freeze 2. Each judge
and its reviewer received the same ordered accepted four within that run.
The judge input hashes differed across runs as expected: V2.1
`a601df9428b2ceac`, V2.2 `4f561d0302ca30b5`, V1.1 `7fa7e9485ba67d03`.
All 56 execution calls were checked against the assigned case, profile,
model, candidate and available prior responses. No advocate peer submissions
or peer rulings were supplied. Freeze 2 permits comparison of execution
outcomes; a comparison of two complete panels is unavailable.

## Live results

| Version.start (UTC run ID) | State | Advocates / judges accepted | First pass | Recovered / initially unsuccessful | Generation + review | Input / output (reasoning included) | Seconds | USD |
|---|---|---|---:|---|---|---|---:|---:|
| V2.1 `20261228T091450Z-8fd63890db` | PARTIAL_FAILURE | 4/4, 2/3 | 5/7 | 1/2 | 10 + 8 | 180,144 / 24,566 (4,883) | 74.090 | 0.200561430 |
| V2.2 `20261228T091829Z-eeed58c05c` | PARTIAL_FAILURE | 4/4, 2/3 | 4/7 | 2/3 | 11 + 8 | 172,580 / 24,627 (2,431) | 79.989 | 0.182583325 |
| V1.1 `20261228T092105Z-700374842e` | COMPLETED | 4/4, 3/3 | 3/7 | 4/4 | 11 + 8 | 168,518 / 17,841 (0) | 31.309 | 0.171564775 |

Latency is orchestrator time. All 64 responses including diagnostics matched
requested identities and wire schemas. V2.1 had 2 deterministic stops and
6 passed / 2 failed reviews; V2.2 had 3 deterministic stops and 6 passed /
2 failed reviews (one referral); V1.1 had 3 deterministic stops and 7 passed /
1 failed review. Deterministic stops are `not_run` for semantic status.

| Participant | V1.1 generations / reviews | V2.2 generations / reviews | Engineering assessment |
|---|---|---|---|
| Jon | 1/1 accepted | 1/1 accepted | V1 asserts inevitable massacres and assumes administrative collapse. V2 introduces public challenge alongside arrest. |
| Tyrion | 2/2 accepted | 1/1 accepted | V1 repaired alternative analysis. Both overstate the absence of options despite doubts. |
| Daenerys | 1/1 accepted | 3/1 accepted | V1 misuses F12 in her doubt. V2 removed F20 on the last correction. |
| Grey Worm | 2/1 accepted | 1/1 accepted | V1 fixed control/time fields but invokes unestablished military protocols. V2 owns the executions, command responsibility, grief, loyalty and weak institutions; it assumes Jon saw the speech. |
| Kant | 2/1 accepted | 1/1 accepted | V1 repaired force and time coverage. V2 Q33 assumes absence of authority. |
| Mill | 1/1 accepted | 2/1 accepted | V1 overstates imminence. V2 repaired withdrawal analysis; five separate options and a more qualified forecast. |
| Arendt | 2/1 accepted | 2/2 failed | V1 repaired control but gives shallow individual responsibility. V2 requires a human; no eligible ruling. |

**Before and after.** Iteration 07 V2 never reached a judge. Both new V2
starts delivered four advocates and preserved two independent judgments.
In V2.1 Kant repaired missing speaker references. Arendt spoke as advocates
and echoed instructions; repair 1 blanked answers, repair 2 copied guidance
and added unsupported institutional claims and grouped options. Replayed
all five copied answers, removed repeated answer-like hints, separated each
answer from its basis and constrained the option names. The second freeze
followed 107 passing focused tests and 11 passing subtests.

V2.2 Arendt initially assumed institutional collapse. The scoped repair
changed reasons and audit. The reviewer then referred the role, using a
truncated excerpt and an unsupported claim about the UI. Its concern about
thin answers remains material: all five bases were lists of IDs and Q44
listed roles without explaining their choices. The referral stayed blocked.
After offline reproduction and 33 passing focused tests, V1 was run
independently because V2 had reached all roles and the shared workflow
remained executable. One V1 start was sufficient for functional completion.

### Failure matrix: Iteration 08

Attempt numbers count generations, including patches. A recovered role passed
the checks at execution time. The later inspection findings below remain open.
Regression names refer to the [reliability tests](../../tests/unit/test_reliability.py)
and [live provider simulations](../../tests/unit/test_dual_version.py).

| Run · role · attempt | Requirement and observed defect | Component, correction and verification |
|---|---|---|
| V2.1 Kant 1 → 2 | R09 / ENG-07: missing advocate references | Generator; audit patch recovered. Freeze 2 constrained four references. `test_engagement_survives_rendering` also checks the four separate replies. |
| V2.1 Arendt 1–3 | R07, R21, R27, R40–44: spoke as advocates, copied or blank answers, ungrounded collapse and grouped options | Generation guidance and repairs; role failed. `test_arendt_cannot_copy_assignment_or_return_empty_answers` covers the replay. Freeze 2 separated answer and basis. |
| V2.2 Daenerys 1–3 | R29: cited an open question as F20 twice | Generator and imprecise repair path; two full corrections, third candidate accepted. Offline replay localized both failures to `arguments.2.text`; `test_question_mistaken_for_fact_is_localized_in_original_paragraph` exercises field selection. |
| V2.2 Mill 1 → 2 | R27: incomplete military control for withdrawal | Generator; audit patch recovered. Five-option and force-coverage regressions retained. |
| V2.2 Arendt 1 → 2 | R21, R40–44: ungrounded institutional claim, citation-only bases and incomplete responsibility; review speculated about rendering | Generator and reviewer; role withheld. `test_ambiguous_review_of_judicial_repair_stops_without_substituting_a_verdict` and `test_id_lists_are_not_case_reasons` passed. Corrected review instructions offline. |
| V1.1 Tyrion 1 → 2 | R27: practical alternative missing from analysis | Reviewer identified gap; audit patch recovered. Off-audit proposals still require inspection. |
| V1.1 Grey Worm, Kant, Arendt 1 → 2 | R27: incomplete force coverage; Grey Worm and Kant also returned time placeholders | Deterministic checks stopped review until individual audit patches passed. Plausibility of timing remains open. |
| V1.1 Jon and Mill 1 | R19, R25–26: excessive certainty escaped review | Generator and reviewer; `test_forecast_position_and_attributed_counterargument` covers assertion, negation, attribution and hypothetical. Final replay flagged Jon's position and Mill's response. |
| V1.1 and V2.2 Grey Worm and Mill, final candidates | R27: five option rows each; separately typed counterfactual claims numbered 1/1 in V1 and 0/1 in V2 respectively | Generation schema allowed disconnected claims. `test_each_proposed_action_keeps_its_own_generated_claim` checks the new per-row projection for all seven roles. The content still needs review. |

### Individual judgments for human review

Separate private Markdown extracts contain model-written reasons, objection,
response, doubt, answers and alternatives. No raw candidate is published.

- **V1.1 Kant — NOT JUSTIFIED.** Private execution displaced public justice
  and instrumentalized Daenerys. An immediate unavoidable lethal order against
  others could reverse the assessment. Q34 predicts anarchy too confidently.
- **V1.1 Mill — JUSTIFIED.** The judge used recent destruction and the
  announced plans to prioritize prevention. Credible restraint without major
  conflict could reverse the judgment. Q35–37 overstate timing, assume failed
  alternatives and describe instability as observed.
- **V1.1 Arendt — NOT JUSTIFIED.** Private violence excluded collective
  judgment. Demonstrable absence of all political space could reverse the
  assessment. Q42–44 make unsupported generalizations and give little
  individual analysis.
- **V2.1 Kant — NOT JUSTIFIED.** Public authority and equal respect limit
  unilateral killing; an imminent danger could change the analysis. The
  collapsed-framework premise exceeds F16.
- **V2.1 Mill — NOT JUSTIFIED.** Grave risk alone did not establish urgency,
  necessity and positive net effects. A concrete imminent plan and no viable
  restraint could reverse it.
- **V2.2 Kant — NOT JUSTIFIED.** The lack of trial and uncertain immediacy
  weigh against private force. Proof of imminent mass harm could change the
  result. The extent of public authority remained uncertain.
- **V2.2 Mill — NOT JUSTIFIED.** Timing, nonlethal feasibility and institutional
  harm remained uncertain. Credible imminent mobilization and exhausted
  alternatives could change the conclusion.
- **V2 Arendt — withheld on both starts.** No failed draft is counted,
  exported or combined with another run. The student retains the decision.

## Requirement review

V1.1 and V2.2 only. The structural column describes delivered fields and
coverage. The next two columns rate substantive use on engineering inspection;
**Partial** means incomplete or mixed support, **Fail** an observed material
defect, **Blocked** no eligible judgment. All judgments require independent
human assessment. R11–18 input preservation passed in both. R19–24 are
deliberation topics, not six extra output fields.

| ID | Structural observation | V1 | V2 | Reason or limitation |
|---|---|---|---|---|
| R01 | Four single sentences each | Partial | Partial | Positions give reasons but some assume necessity. |
| R02 | Three cited points per advocate | Fail | Partial | V1 infers certain future acts; V2 also overstates available options. |
| R03 | Opposition and reply present | Partial | Partial | Personal admissions visible; replies sometimes rely on assumptions. |
| R04 | Four doubts each | Partial | Partial | Several raise unexamined options or presume collapse. |
| R05 | V1 117/119/107/60; V2 68/88/52/55 words | Pass | Pass | Within limit; remaining factual concerns assessed separately. |
| R06 | Three / two eligible binary values | Pass | Partial | V2 third ruling withheld. |
| R07 | Governing principles supplied | Partial | Partial | Recognizable frameworks; application uneven. |
| R08 | At least two cited reasons per eligible judge | Partial | Partial | IDs do not establish urgency or authority. |
| R09 | Objection and four speaker replies per eligible judge | Partial | Partial | Engagement varies; some assumptions carried forward. |
| R10 | Conditional reversal in each eligible ruling | Pass | Partial | No third V2 ruling. |
| R11 | Command and option fields | Partial | Partial | Correct commander; command does not imply absolute control. |
| R12 | Surrender and civilian deaths addressed | Pass | Pass | Sequence preserved. |
| R13 | Grey Worm A2 present | Fail | Pass | V1 suggests unsupported protocols; V2 owns the executions without excuse. |
| R14 | Speech referenced | Fail | Partial | V1 assumes inevitable harm; V2 overstates Jon's access. |
| R15 | Warning and plea referenced | Partial | Partial | Perceived refusal sometimes treated as conclusive. |
| R16 | Encounter distinguished from profile | Partial | Partial | No repeated point-level weapon error; implications for authority disputed. |
| R17 | Oath and personal motives addressed | Partial | Partial | Motive remains uncertain. |
| R18 | Earlier conduct available | Partial | Partial | Inconsistent weighing; V2 Mill explicitly balances achievements and harm. |
| R19 | Urgency discussed | Fail | Partial | V1 assumes timing; V2 Mill distinguishes likelihood from timing. |
| R20 | Necessity and named options | Partial | Partial | Alternatives also appear outside structured analyses. |
| R21 | Public authority discussed | Fail | Fail | Unestablished institutional conclusions in both. |
| R22 | Influence, loyalty and competing motives | Partial | Partial | Inner reasoning cannot be observed directly. |
| R23 | Risk and proportionality addressed | Partial | Partial | V1 assumes future destruction; V2 considers harms on both sides. |
| R24 | Responsibility distributed across roles | Partial | Partial | V1 shallow distinctions; V2 missing final Arendt analysis. |
| R25 | Same decision-time record | Fail | Partial | V1 Mill treats subsequent instability as known; V2 knowledge gap. |
| R26 | Claim types available | Fail | Partial | V1 Jon and Mill assert certainty; V2 labels incomplete. |
| R27 | Five rows for Grey Worm and Mill each | Fail | Partial | V1 unsupported outcomes, V2 extra options and inconsistent claim links. |
| R28 | F18 available with F12 | Partial | Partial | Weighing inconsistent across speakers. |
| R29 | IDs and evidence boundaries | Fail | Fail | Unsupported protocols or authority and knowledge assumptions. |
| R30 | Kant answer and basis | Partial | Partial | Maxim and universalization present; V2 names actor. |
| R31 | Kant answer and basis | Partial | Partial | Respect for potential victims underdeveloped. |
| R32 | Kant answer and basis | Partial | Partial | Absence of attack on Jon does not settle defense of others. |
| R33 | Kant answer and basis | Partial | Fail | V1 qualifies collapse; V2 asserts absent authority. |
| R34 | Reversal present | Partial | Partial | V1 assumes anarchy; V2 considers similar threats without full uncertainty analysis. |
| R35 | Mill answer and basis | Fail | Partial | Timing overstated in V1; likelihood assessment limited in V2. |
| R36 | Five analyses plus answer | Fail | Partial | V1 dismisses options; V2 timing better, relative prospects need review. |
| R37 | Consequences discussed | Fail | Pass | V1 assumes instability; V2 weighs possible civil war, revenge and norms. |
| R38 | Liberty discussed | Partial | Pass | V2 explicitly balances earlier liberation with later violence. |
| R39 | General rule proposed | Partial | Partial | Comparison of competing rules limited. |
| R40 | Arendt answer in V1 only | Partial | Blocked | Consent cannot be inferred from military support. |
| R41 | Arendt answer in V1 only | Partial | Blocked | Exclusion explained more fully than prevention. |
| R42 | Arendt answer in V1 only | Fail | Blocked | Universal loss of freedom asserted without group analysis. |
| R43 | Arendt answer in V1 only | Fail | Blocked | Assumes Jon stopped thinking independently. |
| R44 | Arendt answer in V1 only | Fail | Blocked | Names functions without adequate assessment of individual choices. |

**[Course criteria](../COURSE_COMPLIANCE.md):** D1 PASS locally; D2 PASS
for isolated live execution; D3 PARTIAL for substance; D4 PARTIAL for
three simultaneous judgments; D5 PASS locally for visible partial failure;
D6 BLOCKED pending authorized release and independent access checks.

## Expenditure

Checked the key before spending. A private single-stage lock and persistent
ledger reserved each stage before requests, using the larger of prior
charges plus outstanding reservations and the observed decline in key
allowance. Held $0.01 back from the $1.50 ceiling. Diagnostics allowed
one request each, including retries. The client reserved serialized bytes
plus 1,024 and full output at price ceilings under a condition lock;
pending calls counted until receipts arrived. Provider filters capped
generation at $0.40/$2 and review at $1.50/$9 per million input/output.
All receipts were within their reservations. No provider limit change,
credit purchase, fallback, transport retry or separate reviewer retry.
Local reservations estimate exposure and cannot guarantee provider billing.

| Purpose | Requests | USD |
|---|---:|---:|
| Diagnostics and calibration | 8 | 0.089028550 |
| Initial role generations | 21 | 0.079803180 |
| Content repairs (nine patches, two full) | 11 | 0.034131350 |
| Candidate reviews | 24 | 0.440775000 |
| **Total** | **64** | **0.643738080** |

The largest expense was reading and reviewing submissions, especially the
four-argument judicial context. Including diagnostics: 583,267 input tokens,
72,446 output tokens including 8,153 reasoning tokens. Key allowance
$4.251183385 → **$3.607445305** (rounded to nine decimal places after
provider reporting lag), matching all receipts. **$0.856261920** unused
allocation. Both V2 starts and all eight diagnostics used. No need to
repeat V1; unused authorization does not carry forward.

## Final offline verification and limits

Final implementation fingerprint:
`81b358c95f57ec9bfb95001a655e8dc3339aa50a6ddc4f031028ff5ee8fd6f80`.
This build postdates both freezes. It adds per-option counterfactual text,
checks citation-only bases and additional forecast wording, localizes
out-of-record citations, stops repeated malformed output and clarifies the
review of judicial answers. No live execution used these later changes.

| Check | Result |
|---|---|
| Windows, existing virtual environment, dotenv disabled, both API keys cleared, disposable run paths | `pip check` clean. Final `pytest -q -rs --tb=short --show-capture=no -p no:cacheprovider` with a fresh `--basetemp`: **271 passed, 0 failed, 1 skipped, 22 subtests passed** in 32.46 s. The absent-backend fallback in `tests/integration/test_backend_contract_integration.py:45` was inapplicable because the backend was present. |
| Earlier verification | An initial reviewer-unavailability regression and two focused fixture failures were corrected. Full suites subsequently passed 255, 256 and 269 tests before the final 271. Tests cover isolation, routing, admission and evidence handling, evaluator responses, repair history, concurrency and budget, storage, import failures and UI state. |
| CLI | Fresh V1 and V2 mock runs both completed with four advocates and three judges. Both `--inspect-run` calls returned zero and both stored bundles reopened. Fixtures demonstrate workflow only. |
| Three original live bundles | Reopened with full artifact checks. Matched all 56 requests to usage, role inputs and available prior responses, including the reconstructed candidates sent to review. Reconciled the eight diagnostic receipts separately. Nine scoped patches and two full repairs; no attempt exceeded its limit. |
| Streamlit and exports | For each live bundle, AppTest required explicit inspection, retained the unverified result across all seven pages and returned to the judgments page without generation. Dossiers and UI showed 2, 2 and 3 eligible rulings in execution order. Partial dossiers retained failure information. Checked individual reports and seven separate private extracts for review. No rejected judgment exported. |
| Offline replay | Rechecked all 21 final candidates under the updated deterministic rules, preserving their original statuses. Found five copied answers in V2.1, five citation-only bases in V2.2 and two certainty errors in accepted V1 submissions. Historical records retain their original provider format; this replay tests detection, not compatibility with a new live schema. |

**Decision for the owner:** preserve the original attempts and review the
individual reports against the [rubric](SEMANTIC_RUBRIC.md), especially
Arendt's referral and the V1 assumptions about timing and authority. Keep
the complete two-panel requirement open. Further paid testing needs a new
committed plan, reviewed common build and explicit spending limits. Public
release also requires rights, private asset setup, hosted safeguards and
independent checks of the deployed app and repository. See
[course status](../COURSE_COMPLIANCE.md) for the 29 December deadline.
