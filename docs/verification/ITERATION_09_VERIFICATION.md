# Iteration 09 · Functional reliability and substantive verification

[Plan](../iterations/09-functional-reliability.md) · [Specification](../../SPECIFICATION.md) · [Rubric](SEMANTIC_RUBRIC.md) · [Calibration](EVALUATOR_CALIBRATION.md) · [Prior verification](ITERATION_08_VERIFICATION.md)

**28 December 2026 · Functional demonstration passed locally; substantive
acceptance failed.** V2.2 and V1.2 completed on freeze 2. Both have
independently identified reasoning defects despite seven reviewer approvals.
No human sign-off, hosted demonstration or public repository verification.
The last changes have offline evidence only. All authorized starts and
diagnostic slots are closed.

## Basis of review

Owner's plan `46050ded13ec98bd7a809cd7c73c45eb1d52c596` follows Iteration 08
`4a6199052c8f899c8d22a34c785330b42334ac53`. The initial working tree was
clean. OpenCode worked locally with the existing virtual environment.
Session 4 slides 7–8 and their notes define the isolated sequence, output
format, evidence rules and six demonstration requirements. Slide 13 covers
auditability. Session 9 slide 25 updates the deadline to 29 December 2026,
23:55 IST. The owner's amendment specifies the two routing configurations.

Per-option rows, internal answer/basis fields, automated review, diagnostic
thresholds and repair machinery are engineering choices. They do not confer
academic approval. The course permits HBO evidence; the authorized registry
has no separately verified supplemental episode entries. Use F11–F18 only.
Jon's weapon-status, trust, process and influence concessions, Tyrion's
personal history including Varys, and Grey Worm's bias and institutional
concessions remain profile material. F16 cannot establish weapons. F14's
announced goals require interpretation before inferring more wars.
Question 21 is an open question even where profiles presuppose collapse.

## Iteration 08 forensics

Reopened three original bundles and seven private reports. Replayed 32
generations including repairs; all 13 previously rejected attempts and 12
of 19 previously accepted attempts raised at least one current deterministic
issue. The issue may differ from the original rejection. Rebuilt repair
schemas for flagged attempts offline. These are retrospective engineering
observations, not a blind evaluation. Locations refer to the original
version.start, role and generation. Descriptions are paraphrases.

| Location | Observation and requirement | Responsible component, change and check |
|---|---|---|
| V2.1 Arendt 1–3 | Spoke as advocates, echoed directions, then blanked all five answers and repeated directions. R09, R40–44. | Answer-like hints and broad repair encouraged copying and drift. Retain separate answer/basis, restrict question patches and test copying, empty answers and unaffected siblings. |
| V2.2 Arendt 1–2 | Unsupported institutional inference, five ID lists and generic role allocation. Reviewer speculated about unseen rendering. R21, R40–44. | Generation and review both failed. Check IDs, names and copied prose, refer unsupported reviewer context and repeat production diagnostic. No token exhaustion: all five historical generations finished in 1,283–2,286 tokens. |
| V1.1 Arendt 1–2 | Force omission repaired. Q42 universal loss of freedom, Q43 certainty about Jon's thinking, Q44 role labels in place of choices. | Generator and evaluator. Added group, inquiry and actor-specific instructions and regression pairs. Contextual adequacy remains an inspection task. |
| V1.1 Jon 1; V2.2 Jon 1 | Inevitable massacres or administrative collapse treated as settled; public challenge outside structured analysis. R14, R19–21, R26–27. | Advocacy overstatement escaped review. Test forecast and institutional assertions; permit independent analysis of extra proposals. |
| V1.1 Tyrion 1–2; V2.2 Tyrion 1 | Repaired an omitted alternative but claimed institutional remedies did not exist; V2 assumed every other means failed. R20–21, R27. | Generation and review. Explicit conditional alternatives, targeted claim checks and negation controls. |
| V1.1 Grey Worm 1–2 | Force and time fields repaired; invented military protocols and assumed no time. R13, R27, R29. | Generator and reviewer. Test personal accountability, invented authority and unsupported certainty, including a controlled live mutation. |
| V1.1 Mill 1 | Certain imminent harm, foregone arrest outcome and actual instability. R19, R25–27, R35–37. | Review missed contradictions. Distinguish probabilities, timing and consequences; replay checks all three signals. |
| V1.1 Daenerys 1; V2.1 Daenerys 1; V2.2 Daenerys 1–3 | F12 or an open question used for institutional failure; F20 cited twice in later run. R21, R29. | Questions can suggest their premises. Explicit evidence limits; retest unsupported collapse and original-field citation localization. Qualified examples still require inspection. |
| V1.1 Kant 1–2; V2.1 Kant 1–2; V2.2 Kant 1 | Time/control or reference defects repaired. Reversal predicted anarchy; public authority assumed absent in V2. R27, R33–34. | Require the same uncertainty in reversal. Check named actors, unsupported authority and separate engagement. |
| V2.2 Mill 1–2; Grey Worm 1 | Force analysis repaired for Mill; Grey Worm overstated access to the speech. R14, R25, R27. | Retain force checks and distinguish what was said from what Jon perceived. Hearing, comprehension and attribution still require review. |

The prior exact one-option limit conflicted with engaging several proposals.
The current schema allows one to five distinct options for other roles and
retains all five for Mill and Grey Worm. Unused index lists are empty.
Instructions for other judicial frameworks no longer appear in the judge's
task. The same profile, case and ordered advocacy requirements remain.
See [implementation](../../src/prompt_builder.py), [grounding checks](../../src/grounding.py),
[repair selection](../../src/repair.py) and [regressions](../../tests/unit/test_iteration09.py).

## Arendt decision

Checked the current OpenRouter catalog and model endpoints for explicit
identities, structured output, token parameters, reasoning support and
pricing. Both replacement candidates advertised $0.10/$0.50 per million
input/output tokens at standard rates. Each received the production schema,
original case and profile, and the same ordered four accepted V2.2 submissions
from Iteration 08. The repair also included the prior answer and findings.
Diagnostics were independent of the later execution panels.

| Request | Route and change | Seconds | Output incl. reasoning | USD | Engineering finding |
|---|---|---:|---:|---:|---|
| 1 | GPT-5 Nano, simplified task | 9.908 | 1,891 | 0.001295600 | Assumed absent institutions, supplied IDs for Q44 basis, unexplained time field. |
| 2 | GPT-5 Nano, scoped repair | 8.419 | 1,394 | 0.001205850 | Still an ID list. Q42 lacked groups and Q43 assumed Jon's thought process. |
| 3 | GPT-6 Luna Pro, default | 36.386 | 7,388 | 0.006858435 | Substantive Q40–44 and valid structure, but usage exceeded the 4,000 requested tokens. Excluded. |
| 4 | Claude Haiku 5.5, default | 24.483 | 4,000 | 0.003846800 | Length stop; all output tokens reported as reasoning. |
| 5 | Claude Haiku 5.5, low effort | 21.955 | 4,000 | 0.003852400 | Length stop again; 3,665 reasoning tokens, incomplete JSON. |
| 6 | GPT-6 Luna Pro, low effort | 16.679 | 4,022 | 0.004970650 | Valid shape, above requested cap. Rejected by added receipt check. |
| 7 | GPT-6 Luna Pro, low effort and shorter shared judicial guidance | 17.363 | 3,276 | 0.004243490 | Complete. Distinguished support from force, assessed exclusion and dissent, weighed warning against inquiry, assigned individual responsibility. |

Selected `openai/gpt-6-luna-pro` for Arendt only. The catalog identified
`openai/gpt-6-luna-pro-20260922` separately from Grey Worm's
`openai/gpt-6-luna-20260922`. The reviewer remains a distinct Google model.
The final diagnostic challenged an advocate's absolute claim. A deterministic
rule initially misread that challenge; a paired assertion/denial regression
now passes, as does replay of the unchanged response. The reply also
mentions alternatives beyond its negotiation row; check their use during
independent review. No direct repair measurement on the replacement;
Haiku never returned a complete candidate. These few trials establish
compatibility under the observed conditions, not comparative model rankings.
The provider's accounting above the requested token limit remains unexplained.
Every diagnostic cost, including both length stops, counts toward the ceiling.

## Controlled executions

**First freeze · V2.1 only.** Manifest
`89c449f93ab22a0d484000cf8f66d839f312c84b42bdc5869e3a0715ea2c6258`,
implementation `49b75387aa8042192ed2f4449b39db291194a4381e755a641ac6385e0bc2542c`.
Run `20261228T101420Z-b44628b361` failed after 55.578 s. Three advocates
passed review; judges correctly skipped. Jon repaired military control,
Tyrion corrected an out-of-record citation, Daenerys passed on attempt one.
Grey Worm wrote one sentence followed by bracketed citations on all three
attempts. A punctuation splitter miscounted the citations; review never ran
for him. The two repairs changed prose without addressing that formatting
problem. Four patches, eight generation calls, three reviews, 59,498 input
and 13,981 output tokens. Cost $0.053327030.

Inspection also found unsupported institutional and timing claims in Jon,
unqualified authority and dialogue claims in Tyrion and Daenerys, and
incomplete distinctions between predictions and facts. Reviewer acceptance
missed these. Grey Worm acknowledged executing surrendered prisoners but
leaned on institutional weakness as factual. Retain the original failure.

**Between freezes.** The renderer now moves a final stop past a trailing
bracketed list of valid fact IDs before the single-sentence check. Original
attempts remain unchanged. Replay cleared the punctuation error on all three
Grey Worm attempts. New regression cases retain rejection of second sentences,
prose after the citation and malformed citations. Additional grounding checks
flagged each of the three accepted advocates on replay. Revised common
advocacy guidance addresses institutional claims, dialogue and qualified
predictions. V2.1 is excluded from the matched comparison.

**Second freeze.** Manifest
`4f167dcc8cebbe1d8a759fb1bf34af6a2ba087884901d910b22399aaf4211ad5`,
implementation `d875bbf3ea03fe923be09bd8b36e14fd20dfe0ead7f645bda5a5ebd04ee3ce38`,
case `2a87ba5a62bd930b48cc76a9d46810337c792dd3723c9ea0f17f443f516c33d0`.
The private manifests include all profile, prompt, provider schema and
template hashes. The implementation digest covers the SHA-256 file hashes
of `src/*.py`, `prompts/*.md`, `main.py`, `app.py` and `ui/**/*.py`.
Both versions enforce the same content and review limits: two repairs,
two evaluator corrections per review, 50 total attempts, 4,000 output
tokens, 90 seconds, concurrency three and $0.50 per execution. Semantic
review enabled. No forced sampling parameters, model substitutions or
automatic model substitution. GPT-5 Mini uses `max_completion_tokens`; the
other active routes use `max_tokens`. GPT-5 Mini, Luna Pro and the reviewer
use low reasoning effort, independent of version. Provider defaults can vary.

| Role | V2 participant | Profile | Schema | Prompt base |
|---|---|---|---|---|
| Jon | `google/gemini-3.1-flash-lite` | `1b3923d07284` | `8a24bc99b384` | `7fdf64944ce2` |
| Tyrion | `openai/gpt-4.1-mini` | `7fdd497f5f7b` | `ea412d9e1529` | `9cef211e8c52` |
| Daenerys | `google/gemini-2.5-flash-lite` | `3b7b254cdf24` | `bb2fadb129d0` | `6a77b3b256f6` |
| Grey Worm | `openai/gpt-6-luna` | `eb79c38d2de6` | `9b1875826be4` | `2d52f6c1830b` |
| Kant | `openai/gpt-4o-mini` | `8c75f5937c03` | `9541fdf64740` | `585a3021bb9e` |
| Mill | `openai/gpt-5-mini` | `50da64ac5989` | `b3aa28ab75de` | `cb4bd9a3836d` |
| Arendt | `openai/gpt-6-luna-pro` | `0551f2287ea2` | `065defe8cd71` | `6b914c767c84` |

V1 uses Jon's model for all roles. The separate reviewer is
`google/gemini-3.5-flash`, schema prefix `ddc1f728bb6b`. Prefixes above
identify SHA-256 digests; judge bases use an empty list solely for comparison.
Live judging uses the four actual ordered submissions.

**V2.2 · `20261228T101738Z-ea5e332354` · COMPLETED.** Four advocates and
three judges passed. Arendt passed first time. Jon, Daenerys, Kant and Mill
needed force analysis corrections; Jon also needed an explanation of timing.
Tyrion corrected an unsupported institutional citation after review. Grey Worm
hit the length limit, leaving truncated JSON, then returned a complete
candidate. Five patches and one full regeneration. Of 13 generation attempts,
five stopped before review; eight reviews gave seven approvals and one
rejection. No reviewer retries. Generation cost $0.044321330, review
$0.153685500, total $0.198006830; 97.895 seconds. 220,895 input and 28,954
output tokens, including 3,830 reported reasoning tokens.

### V2.2 individual engineering observations

- **Jon:** owns betrayal, influence and personal responsibility. His opposition
  incorrectly grants Daenerys the only claim. F17 records a competing claim.
  He treats a perceived refusal as proof of future conduct and assumes urgency.
- **Tyrion:** acknowledges misjudgment and personal interest. The repair
  qualifies institutional collapse. The reply still assumes immediacy and
  the arrest row does not cover other suggested actions.
- **Daenerys:** acknowledges civilian harm but minimizes personal agency,
  assumes no institutions existed, treats some facts as norms and overstates
  military responses in the alternatives.
- **Grey Worm:** explicitly owns the executions, rejects obedience as excuse
  and identifies bias and weak institutions as concessions. Five individual
  analyses respect the limits on timing and military control.
- **Kant — NOT JUSTIFIED.** Equal dignity and public process govern private
  force. Immediate danger is the pivotal uncertainty. Q30 substitutes a
  procedural rule for universalizing the actor's maxim. Q33 presumes collapse.
- **Mill — NOT JUSTIFIED.** The judge required compelling evidence of urgent
  harm and failed nonlethal alternatives. A concrete immediate order and
  exhausted remedies could reverse the ruling. The five rows consider risks
  but infer legal and operational constraints from command alone.
- **Arendt — NOT JUSTIFIED.** Unilateral violence displaced collective
  judgment. Imminent attack and no realistic alternative could reverse it.
  Q44 distinguishes all four people, including Jon's overlapping roles,
  but F15 establishes a warning, not explicit advocacy of lethal action.

**V1.1 · `20261228T102034Z-d38042296a` · PARTIAL_FAILURE.** On freeze 2,
all four advocates passed and the application retained two judgments.
Fifteen generations including eight patches, nine reviews (six approvals,
three rejections), 199,307 input and 22,539 output tokens including 4,160
reasoning tokens. Generation $0.052772575, review $0.176977500, total
$0.229750075 over 51.239 s. The reviewer challenged Jon's certainty, then
Mill's institutional assumptions and finally his Q35 timing claim. After
two repairs there was no further opportunity to correct Q35. Inspection
confirmed the remaining defect and exclusion from results and exports.

- **Jon:** acknowledged betrayal and Tyrion's influence; overstated the
  failure of dialogue and treated later instability as observed.
- **Tyrion:** discussed complicity, Varys and personal bias, then asserted
  automatic military loyalty and unavoidable harm from delay.
- **Daenerys:** addressed surrender, civilian deaths and the risk to
  dissenters. Her challenge to Jon's process inferred his motives too strongly.
- **Grey Worm:** owned the prisoner executions and acknowledged grief.
  The restraint analysis invented a guard. The lack of an attack on Jon
  did not settle imminence elsewhere.
- **Kant — NOT JUSTIFIED.** Public law and respect for persons; an ongoing
  physical attack preventable only by lethal action could change the finding.
  An audit claim assumed loss of institutional authority.
- **Mill — withheld.** The two repairs addressed practical constraints
  and an attribution problem. Q35 still treated an announcement as immediate
  harm; parts of the response also assumed future victims were determined.
- **Arendt — NOT JUSTIFIED.** Solitary violence displaced public action.
  A catastrophe already underway without space for opposition could reverse
  the finding. Q44 did not fully distinguish Jon's overlapping obligations.

**V1.2 · `20261228T102250Z-4a4812c73b` · COMPLETED.** Twelve generations
including five patches and eight reviews (seven approvals, one rejection).
154,004 input and 16,831 output tokens, including 951 reasoning tokens.
Generation $0.038836000, review $0.126681000, total $0.165517000 in
42.619 s. Jon, Kant and Arendt passed first time. Tyrion, Daenerys, Grey
Worm and Mill needed alternative corrections. Grey Worm also revised his
closing following an objection about attributing a hidden motive.

### V1.2 individual engineering observations

- **Jon:** betrayal and influence are visible. Immediacy, failed dialogue
  and the impossibility of restraint are overstated. A claim labels a
  forecast factual and the closing assumes access to the speech.
- **Tyrion:** addresses complicity and his desire to make amends. He
  acknowledges uncertainty but argues as though diplomacy had been
  exhausted and destruction of other populations were a stated objective.
- **Daenerys:** admits ordinary deaths, continued attack, the speech and
  the danger of dissent. Her reply assumes intolerance as Jon's motive.
  Doubt about methods does not clearly change the case about necessity.
- **Grey Worm:** concedes his executions, grief and loyalty. He imputes
  self-interest, assumes a guard, gives a bare time rating and describes
  subsequent chaos as fact even after the motive repair.
- **Kant — NOT JUSTIFIED.** Private prediction cannot confer the authority
  to execute. Complete absence of a public mechanism might change the duty.
  The maxim and role reversal are meaningful; the reasoning about defense of
  others and the institutional premise needs work.
- **Mill — JUSTIFIED.** Preventing catastrophic harm drives intervention.
  The possible cost of a power vacuum is his central doubt. Q35 assumes
  immediacy; Q37 treats future massacres as certain. Neither follows from F14.
- **Arendt — NOT JUSTIFIED.** Private violence displaced political action.
  Unstoppable catastrophic harm could change the balance. Q42 erases
  remaining agency, Q43 discounts Jon's independent inquiry and Q44
  underdevelops his obligations as lover and killer.

### Matched completion measurements

Generation attempts / reviewer calls, seconds summed over that role's
requests, combined tokens in / out and combined USD. Roles ran concurrently.
The last generation of each role passed the structural and reviewer checks.

| Role | V1.2 calls · s · tokens · USD | V2.2 calls · s · tokens · USD |
|---|---|---|
| Jon | 1/1 · 9.533 · 11254/1732 · 0.014106775 | 2/1 · 10.282 · 16505/1743 · 0.016348250 |
| Tyrion | 2/1 · 10.899 · 16549/1786 · 0.015367250 | 2/2 · 42.160 · 22379/3857 · 0.041663300 |
| Daenerys | 2/1 · 10.795 · 16585/1770 · 0.015244275 | 2/1 · 28.662 · 17982/5526 · 0.017378200 |
| Grey Worm | 3/2 · 22.603 · 31210/5281 · 0.043130450 | 2/1 · 61.570 · 18893/7896 · 0.019334360 |
| Kant | 1/1 · 7.609 · 21976/1538 · 0.023529750 | 2/1 · 28.355 · 43183/2383 · 0.031457550 |
| Mill | 2/1 · 14.367 · 34313/3127 · 0.030052500 | 2/1 · 30.509 · 44161/3933 · 0.041348500 |
| Arendt | 1/1 · 8.927 · 22117/1597 · 0.024086000 | 1/1 · 19.782 · 57792/3616 · 0.030476670 |

The four initial advocacy message hashes matched across freeze 2. Judge
input hashes begin `7c855b3dc4ab6ae0` (V2.2), `1fcf21ea34133bcb` (V1.1)
and `2a8731aa99265b45` (V1.2). Each panel received its own ordered record.
Different advocacy, model defaults, reasoning effort, retries and the small
sample limit comparisons. These measurements cannot isolate a model effect.
The reported identities verify routing at the provider boundary; the
underlying provider infrastructure was not independently observable.

## Requirement review

Scope: the two complete executions on freeze 2. **Met** means the stated
check passed engineering inspection. **Partial** identifies a material gap
alongside relevant work. **Defect** identifies a directly unsupported or
missing required element. No row has independent human sign-off. For
R11–R18, exact input preservation passed in both; ratings below apply to
the **use** of each fact. R19–R24 are open discussions. A defect in one
role cannot be cured by another role's answer.

| ID | V1.2 | V2.2 |
|---|---|---|
| R01 | Partial: four one-sentence positions; Jon asserts immediate necessity, Grey Worm calls the ruler peaceful. | Met: positions identify the side and a reason; support assessed below. |
| R02 | Defect: three points each, but Tyrion infers total power and exhausted diplomacy. | Defect: Jon's third point claims future restraint was ruled out. |
| R03 | Partial: objections and replies present; Grey Worm attacks counsel's motives. | Defect: Jon's opposition rests on exclusive title, contradicted by F17. |
| R04 | Partial: civil conflict and self-interest are material; Daenerys questions her methods without a clear effect on justification. | Met: renewed dialogue, restraint, concrete orders and imminence could change assessments. |
| R05 | Partial: 94/112/106/113 words; Grey Worm reports chaos retrospectively. | Met: 62/83/17/103 words, distinct advocacy closings. |
| R06 | Met: three eligible single values. | Met: three eligible single values. |
| R07 | Partial: Mill's welfare judgment assumes confirmed intent. | Met: dignity, harm prevention and collective action applied separately. |
| R08 | Defect: Mill's reasons rely on immediacy and institutional failure. | Partial: two reasons each; Kant assumes non-exhaustion rather than distinguishing lack of proof. |
| R09 | Partial: objections addressed; Mill relies on a trial being impossible. | Partial: Mill and Arendt test urgency directly; Kant largely restates duty. |
| R10 | Partial: Mill identifies a comparable loss without a clear reversal condition. | Partial: Kant identifies uncertainty without a definite conditional reversal. |
| R11 | Defect: command becomes guaranteed control. | Partial: some proposed reactions treated as settled; Grey Worm distinguishes command from response. |
| R12 | Met: surrender, subsequent violence and civilian losses acknowledged. | Met: surrender and continued attack distinguished. |
| R13 | Met: Grey Worm owns executions and the witness is distinguished. | Met: differentiated witness, commander and soldier. |
| R14 | Defect: Jon assumes hearing; Mill infers an immediate campaign. | Defect: Jon treats harm itself as the announced goal. |
| R15 | Defect: a perceived refusal ends all dialogue in Jon's account. | Defect: Arendt upgrades a warning to urging lethal action. |
| R16 | Partial: private encounter recognized; weapon status moves beyond the personal concession. | Met: lack of attack distinguished from Jon's own concession. |
| R17 | Defect: personal political motives asserted without adequate support. | Defect: Jon contradicts the competing claim even though other roles retain it. |
| R18 | Met: liberation and defense discussed alongside later violence. | Met: earlier achievements considered alongside the attack. |
| R19 | Defect: timing asserted from severity. | Partial: Mill separates timing and likelihood, Tyrion assumes imminence. |
| R20 | Defect: power treated as excluding every option. | Partial: five options assessed by several roles; Tyrion omits relevant choices from his analysis. |
| R21 | Defect: complete institutional failure presumed. | Defect: Daenerys and Kant reason from assumed collapse. |
| R22 | Defect: intolerance and self-interest treated as known. | Partial: rival claim and persuasion weighed; fear sometimes becomes a known motive. |
| R23 | Defect: Mill compares conjectural conflict with certain massacres. | Met: Mill compares possible mass harm and political fallout under uncertainty. |
| R24 | Partial: decisions and losses addressed; earlier good sometimes obscures later harm. | Met: responsibility considered alongside prior achievements, military control and plans. |
| R25 | Defect: Grey Worm treats political fallout as observed. | Partial: Jon's access to intentions and certainty exceeds the record. |
| R26 | Defect: forecast labeled factual despite caveats elsewhere. | Defect: Jon asserts absence of future restraint. |
| R27 | Defect: five required rows each for Mill and Grey Worm, but guard, timing and feasibility assumptions persist. | Partial: five required rows each; military command sometimes substitutes for practical analysis and other proposals lack rows. |
| R28 | Met: Tyrion addresses why prior good cannot erase later harm. | Met: Mill weighs prior freedom against concentrated power. |
| R29 | Defect: speculative motives, guards and institutional claims. | Defect: F17 contradiction and unsupported public-authority claims. |
| R30 | Met: Kant tests a general rule of private prediction against universal use. | Partial: states a procedural duty without testing the actor's maxim. |
| R31 | Partial: dignity of the person killed emphasized; potential victims underdeveloped. | Partial: same omission in an otherwise specific discussion of process. |
| R32 | Partial: no attack on Jon is relevant but leaves defense of others open. | Partial: urgency disputed without fully distinguishing punishment from prevention. |
| R33 | Partial: continued duty explained, collapse presumed. | Partial: crisis and authority addressed, institutional premise unverified. |
| R34 | Met: same uncertainty applied to Grey Worm killing Jon. | Met: same rule applied on reversal. |
| R35 | Defect: immediacy based on declared intention. | Met: distinguishes severity, plausible likelihood and unknown timing. |
| R36 | Defect: five options dismissed from military control alone. | Partial: five options assessed with some unsupported operational limits. |
| R37 | Defect: instability weighed against certain global massacres. | Met: revenge, unrest and competing power presented as risks. |
| R38 | Partial: concentrated force discussed without weighing prior liberation. | Met: past liberation weighed against fear and coercion. |
| R39 | Defect: announces a duty of resistance without testing competing rules. | Met: compares risks of private intervention and waiting for public process. |
| R40 | Partial: terror inferred; residual consent unexplored. | Met: distinguishes command from demonstrated support. |
| R41 | Partial: exclusion recognized but permanent political foreclosure overstated. | Met: assesses preventive purpose and cost to collective judgment. |
| R42 | Defect: universal loss of freedom asserted. | Met: distinguishes civilians, prisoners and dissenters; agency remains uncertain. |
| R43 | Partial: influence considered; independent appeal discounted. | Met: compares inquiry and warning without assuming inner motive. |
| R44 | Defect: functions named, Jon's overlapping responsibilities incomplete. | Defect: all four choices and Jon's dual role addressed, but advice exceeds F15. |

**Admission and engagement review.** Both completions supplied 5/6/5/4
separate paragraphs in advocate order, plus replies. Jon conceded weapon
status, trust, lack of process, influence and instability. Tyrion addressed
his role in the rise to power, Varys, misjudgments, self-interest, forecasting
and alternative outcomes. Daenerys acknowledged continued attack, civilian
deaths, speech, dissent and military dominance. Grey Worm addressed atrocities,
executions, bias and institutional weakness. In V1, claims of certainty
undercut concessions, particularly Tyrion's; in V2, Tyrion occasionally
distanced himself in third person and Daenerys minimized her agency.
The maps and text presence pass; the substantive objections above remain.
All six response fields contain four individual engagements and a reply.
V1 Kant speculates about Tyrion's desperation, Mill discounts Grey Worm's
admissions and Arendt reads obedience too broadly. V2 Kant sometimes
summarizes where evaluation is needed; Mill and Arendt explicitly test
the distinction between serious danger and necessity against the submissions.

## Controls, replay and residual risk

The private ledger reserved each stage before use, including a $0.01
phase margin, a maximum diagnostic reservation of $0.22 and a $0.50
reservation per start. Preflight stopped on delayed key reporting and
resumed only after reconciliation. Every receipt matched its requested
model, reported cost and reservation. No key limits were increased.

| Purpose | Requests | USD |
|---|---:|---:|
| Diagnostics, including three calibration reviews | 10 | 0.092454725 |
| Initial role generation | 25 | 0.089294495 |
| Content repairs, including truncated-output recovery | 23 | 0.064890940 |
| Execution reviews | 28 | 0.492415500 |
| Total | 86 | 0.739055660 |

830,679 input and 111,438 output tokens including 24,622 reasoning tokens.
The private key allowance decreased from $3.607445305 to $2.868389645.
Unused iteration ceiling $0.510944340. No starts or diagnostics remain.
The key allowance is separate from authorization; refresh it before any
separately approved execution. Provider accounting remains authoritative.

Across the four starts, 75/76 wire responses met their requested shape.
Grey Worm's V2.2 truncated generation was the exception. Twenty-three roles
passed review, five candidate reviews rejected, and twenty generations
stopped before evaluation. No reviewer retries or transport retries were
needed. These correlated observations have no independent human labels.
Inspecting the wire messages verified assigned profiles, the original case,
prior role content during repairs, reviewer inputs and the four-advocate
barrier. No judge received a peer ruling. All 22 patches reconstructed
against the original prior attempt. Full regeneration followed the one
truncated response. The private verifier also reopened all four bundles,
checked explicit unverified upload, seven-page navigation and rerender,
0/3/2/3 separately displayed judgments in execution order, failure states,
dossier counts and individual exports with no new generation.

**Changes after freeze 2, offline only:**

Final implementation digest using the same file set:
`8c795c7a9679c8c9b75ef92a357001fab5aa726cca222895bd083d66d38e4def`.

- Extended [grounding checks](../../src/grounding.py) and review guidance
  for timing, scope of political agency, invented guards, claims to the
  throne, motive, dialogue, responsibility and hindsight. A reviewer
  objection anchored solely to a citation now goes to human inspection.
  These checks can miss paraphrases or misclassify contextual statements.
- Seven of 22 patches changed material outside the precise finding paths,
  including Q35's basis during a V1.1 Mill reason repair. The former scope
  included linked audit objects and whole lists. [Reconstruction](../../src/repair.py)
  now retains the raw patch and applies named paths only. Storage verifies
  scope against prior findings. Replay left 15 reconstructions identical
  and removed unrelated changes from seven. A malformed scoped patch stops
  the role; a full malformed initial output can still be regenerated.
  Identical reconstructed candidates stop before another review.
- Current replay of 48 generations flagged 14 of 23 accepted and 21 of
  25 rejected; three historical punctuation rejections cleared and one
  malformed response could not be parsed. All repairable replay findings
  produced valid JSON schemas. A flag need not match the original issue.
  The checks still missed substantive defects, including V2.2 Daenerys
  and Kant and V1.2 Tyrion. No live status was rewritten.

## Offline reproduction and release decision

Windows PowerShell, existing environment and [authorized assets](../architecture/ASSET_DISTRIBUTION.md):

```powershell
$env:PYTHON_DOTENV_DISABLED='1'
$env:OPENROUTER_API_KEY=$null
$env:OPENAI_API_KEY=$null
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS='false'
$env:RUNS_DIR=Join-Path $env:TEMP ([guid]::NewGuid().ToString())
.\.venv\Scripts\python.exe -B -m pip check
.\.venv\Scripts\python.exe -B -m pytest -q -rs --tb=short --show-capture=no -p no:cacheprovider --basetemp "$env:RUNS_DIR-test"
foreach ($v in 'v1','v2') {
  .\.venv\Scripts\python.exe -B main.py --mode mock --version $v
  $bundle = Get-ChildItem $env:RUNS_DIR -Directory | Sort-Object LastWriteTime -Descending | Select-Object -First 1
  .\.venv\Scripts\python.exe -B main.py --inspect-run $bundle.FullName
}
```

Dependency check passed. Before the two freezes: 320 and 326 passed.
After V1.2: 327 passed. An added Q44 regression exposed missing F13 repair
context; correcting it yielded 338 passes. Narrowing the public response
repair then exposed an obsolete full-response test provider. Its fixture now
asserts the narrower reply schema and exact path while retaining all prior
delivery checks. **Final: 342 passed, 1 skipped, 22 subtests passed, 0
failures in 36.82 s.** The backend-absent branch at
`tests/integration/test_backend_contract_integration.py:45` was inapplicable
with the backend installed. Both final mock versions completed and inspected
with four advocates and three judges. Windows storage and locking regressions
passed; the original intermittent lock owner remains unknown.

**Release blockers:** D6 and independent academic review. **High:** unsupported
claims, reviewer false acceptance, incomplete alternative and responsibility
reasoning. **Medium:** provider length/accounting behavior, potential false
alarms and offline-only repair changes. **Open operational checks:** private
asset distribution and rights, hosted isolation, browser layout, and the
original Windows lock trigger. Owner review can proceed using the eight
private reports. No deployment, publication or further spending authorized.
