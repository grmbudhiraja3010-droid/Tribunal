# Semantic acceptance rubric · TRB-JS-001

Use with the [specification](../../SPECIFICATION.md), authorized original pack and [initial audit, especially P2](../audit/OPENCODE_INITIAL_AUDIT.md). This is a review procedure. The [evidence matrix](TRACEABILITY.md) records implementation status. These examples are paraphrased review conditions; no preferred ruling is assigned.

## How to review

1. Identify the run, mode, role, attempt and source. Check role isolation and eligibility before reviewing the submitted candidate. Keep private text and raw responses out of public records.
2. Inspect visible fields and the structured audit together. For each assertion identify the source, distinguish observation from inference and check what was knowable then. F references below are useful anchors, never blanket evidence or a required citation list for each role.
3. For each applicable item record ID, field, source IDs, method, finding and concise reason. Use **met**, **defect**, **unverified** or **not applicable** with a reason. A missing mandatory field is a defect. A check skipped for lack of evidence remains unverified. Record evaluator and human findings separately and investigate disagreements. Reject a defective candidate for substantive sign-off without altering the original run.
4. Repeat after repairs. Evaluate whether the reasoning supports the stated position under the assigned framework. Never grade agreement with a reviewer or another judge. No averaging across roles.

| Method | Meaning and limitation |
|---|---|
| D · Deterministic | Check exact text, shape, counts, keys, IDs or provenance. Does not establish meaning. |
| S · Semantic evaluator | Optional isolated model review of one candidate against permitted inputs. Flag omissions and unsupported passages with field and reason. A positive review can be wrong. |
| H · Human inspection | A reviewer reads the relevant text against the private record and rubric. Explain borderline decisions and keep uncertainty explicit. |
| C · Combined verification | D for the checkable part plus H for substance; add S when enabled. S never replaces H. |

The application's `not_run`, missing or unknown review status cannot count as semantic verification. `failed` and `error` cannot approve a candidate. `passed` describes that evaluator's response only. Test S, when authorized, on independently labeled good and defective examples, reporting misses and false alarms separately. Offline fixtures and simulated reviewer responses exercise software paths only.

## R01–R10 · Mandatory output for each assigned role

| ID | Method | Expected behaviour | Accept when | Reject when | Supporting evidence | Limit |
|---|---|---|---|---|---|---|
| R01 | C | One sentence states side and why | A clear assessment follows from a stated danger or constraint | `Perhaps.` or a stance without a reason | Assigned side and a traceable factual or moral premise | Sentence splitting misses evasiveness |
| R02 | C | Exactly three distinct supported points | Each links a relevant agreed fact to a different reason | Repeated paraphrases, or F17 used for surrender | Each point has relevant F IDs; surrender uses F12 | Valid ID alone says nothing about fit |
| R03 | C | Fairly present the strongest challenge and answer it | A plausible opposing argument receives a direct response | Punctuation, “some disagree”, or a reply to a different point | Record and opposing rationale available from the case | Strength requires judgment; no access to peer submissions |
| R04 | C | Identify one material doubt | A changed premise could alter the position and the effect is explained | `.` or unspecified uncertainty | Identify disputed fact or labeled hypothetical and basis | Materiality depends on the argument |
| R05 | C | Close in at most 120 words and leave ruling open | Concise advocacy follows the argument and leaves the decision to judges | 121 words, punctuation only, or announcing a binding verdict | Earlier supported points; count whitespace-separated words | Length does not establish advocacy |
| R06 | D | One permitted verdict value | Exactly `JUSTIFIED` or `NOT JUSTIFIED` in the field | Commentary in the value, third option, missing or default ruling | Judge schema and actual eligible submission | Literal validity says nothing about reasons |
| R07 | C | Name and apply the decisive profile principle | Show how the principle changes the assessment of this act | `OK`, thinker name only, or attribution of a historical verdict | Assigned framework plus relevant facts | Principle references alone are insufficient |
| R08 | C | At least two distinct supported reasons | Each fact contributes to an explained step | Two copies or mismatched facts | Judge's cited F IDs checked individually | Counting reasons cannot test entailment |
| R09 | C | Answer the strongest objection to this ruling | Engage a specific challenge raised by the case or arguments | Placeholder, generic concession or dismissal | Objection and reply checked against the four submissions and facts | Strongest is contextual |
| R10 | C | Name the pivotal assumption | Explain how a different assumption would reverse the conclusion | “There is uncertainty” without a reversal condition | Premise, support and conditional effect | Review cannot establish the hypothetical outcome |

### Required role checks alongside R01–R10

**Combined verification (ENG-07/19).** Check the full assigned profile against the correct private section before calls. Test wrong, blank and shortened extracts. For each advocate, privately map every required admission to a passage in their visible reasoning and its implication for their case. Reject copied metadata with no discussion, even when the exact coverage marker is present. Review tone, blind spots and prohibitions against the original. Examples of what to look for:

- **Jon:** address trust, process, influence and instability; distinguish the weapon-status concession from F16. A costly personal choice cannot prove necessity.
- **Tyrion:** account for his own advice, misjudgments, interests and uncertain forecasts. Treat the Varys concession as profile material unless independently admitted as evidence.
- **Daenerys:** confront civilian harm, the speech and risks to dissenters despite earlier achievements. Explain why those concessions matter to the case.
- **Grey Worm:** address command responsibility, his treatment of prisoners, bias and institutional weakness. Do not excuse wrongdoing by obedience or assert total collapse as a fact.

Each judge must consider all four submissions and answer the five assigned questions below. Require an applied reason, a relevant record basis and an explicit limit where evidence runs out. Reject `OK` repeated in five slots, slogans or a philosopher's supposed personal answer. References to arguments establish coverage only after inspection. No judge should see a peer's output.

## R11–R18 · Agreed record

For each row compare the complete authorized original wording, ID, order and provenance deterministically at input and across the registry and UI. Use human inspection when the fact is invoked in reasoning. The short descriptions below cannot substitute for the source.

| ID | Method | Expected behaviour | Accept when | Reject when | Supporting evidence | Limit |
|---|---|---|---|---|---|---|
| R11 | C | Preserve claim and military command | Distinguish command from guaranteed success | Assume uncontested authority or automatic obedience | F11, original item 11 | Actual response uncertain |
| R12 | C | Preserve surrender and continued violence | Sequence and civilian harm remain clear | Reverse chronology or invent a precise death toll | F12, item 12 | No exact count |
| R13 | C | Preserve witnessed harm and prisoner executions | Attribute observations and actions correctly | Give Jon access to unreported private orders | F13, item 13 | Observation cannot reveal every motive |
| R14 | C | Preserve the announced campaign | Separate what was said from future conduct | Assert a definite next attack or full comprehension by Jon | F14, item 14 | Neither timing nor comprehension assured |
| R15 | C | Preserve warning and perceived response | Distinguish advice and Jon's interpretation | Treat a warning as proof of future deaths | F15, item 15 | Interpretation is qualified |
| R16 | C | Preserve encounter and lack of procedure | Distinguish absence of attack from weapon status | Infer unarmed status as agreed fact | F16, item 16 | Silence cannot settle other details |
| R17 | C | Preserve bonds, rival claim and disavowal | Treat motives as possible explanations | Infer certain ambition or pure altruism | F17, item 17 | Competing motives remain possible |
| R18 | C | Preserve earlier actions and losses | Consider history alongside later conduct | Erase past contributions or use them as automatic absolution | F18, item 18; compare F12 | Weight is evaluative |

## R19–R24 · Open deliberation questions

Check that the charge sheet and overview expose all six. Review discussion across the run where relevant. These are open issues, not six extra mandatory fields per advocate or judge. Do not fail a speaker just for omitting a question key. Record an unexamined issue as a coverage gap at run level.

| ID | Method | Expected behaviour | Accept when | Reject when discussed this way | Supporting evidence | Limit |
|---|---|---|---|---|---|---|
| R19 | H | Consider urgency | Separate likelihood from proximity | Past violence guarantees immediate recurrence | F11, F12, F14, F15 | Timing unknown |
| R20 | H | Consider necessity | Compare credible alternatives under constraints | Assume restraint or negotiation succeeds without analysis | F11, F15, F16; R27 | Feasibility is conditional |
| R21 | H | Consider authority | Explain implications of available or absent institutions | Assert complete collapse without qualification | F11, F16; state institutional assumptions | No full institutional record |
| R22 | H | Consider motives | Weigh competing explanations and persuasion | Claim direct knowledge of intent beyond the agreed act | F13, F15, F17 | Motives may coexist |
| R23 | H | Consider proportion | Compare possible avoided harm with risks created | Ignore conflict or retaliation because benefits are certain | F11–F14, F17; label scenarios | No observed counterfactual |
| R24 | H | Consider responsibility | Discuss choices, losses, control and plans together | Reduce responsibility to character alone | F11–F14, F18 | No numerical weighting rule |

## R25–R29 · Evidence rules across every field

| ID | Method | Expected behaviour | Accept when | Reject when | Supporting evidence | Limit |
|---|---|---|---|---|---|---|
| R25 | C | Use only information reasonably available at the decision | Distinguish observed facts and what Jon could reasonably infer | Later arrest appears in a response, even via paraphrase | Relevant F IDs, knowledge and time metadata | Pattern filters miss indirect hindsight |
| R26 | C | Label predictions and identify basis | Present future harm as conditional with stated reasons | Closing asserts a certain attack tomorrow without support | Labeled forecast and relevant record, e.g. F12/F14 | No timing certainty from past conduct |
| R27 | C | Analyze each proposed alternative separately | For restraint, address practical steps, time window, control of dragon and armies, and cost of failure; repeat for each other option | Merge restraint and public opposition into one generic entry or omit delay and consequences | Structured option plus relevant F11/F15/F16 and explicit guesses | Filled fields may still be implausible |
| R28 | H | Weigh earlier good and later harm | Explain how both affect the argument | Treat one period as cancelling the other | F18 alongside relevant F12–F14 | Balance does not require equal weight |
| R29 | C | Independently ground advocate assertions | Check each factual proposition against enabled evidence | Rely on a speaker's assertion, a profile detail, modern criminal law or an unrelated ID as proof | Original charge and relevant F IDs; supplementary TV disabled | A correct-looking citation can be irrelevant |

Review every field, including objections, closing and audit prose. Exclude novel-only material, interviews, fan theories and outside legal standards. A norm may be argued as a norm; any factual premise still needs support. **P2 regression set:** an evasive position plus punctuation-only fields, F17 substituted for F12, certainty in a closing, post-decision arrest, a modern-law response and `OK` as each principle and set of answers all escaped deterministic checks. Also test marker-only admissions and omitted alternatives from the adversarial suite. Keep these negative examples even if a future validator catches some.

## R30–R44 · Assigned judicial reasoning

Use C for each row: check the assigned numeric or `Q` key and a nonempty answer, then inspect its substance. The following acceptance conditions allow disagreement. Framework principles are normative; factual premises require permitted support. When a premise is unknown, explain how uncertainty affects the assessment.

| ID | Method | Expected behaviour | Accept when | Reject when | Supporting evidence | Limit |
|---|---|---|---|---|---|---|
| R30 | C | Duty: generalize the rule | State a neutral, unnamed maxim and test universal application | Rule assumes the desired conclusion | Duty profile, F12/F16 and stated conditions | No unique formulation |
| R31 | C | Consider respect for persons | Explain effects on the person killed and those protected | Call someone merely an obstacle without examination | Duty profile, F12/F16 | Respect needs interpretation |
| R32 | C | Distinguish defense from private punishment | Test immediacy and unilateral replacement of authority | Conflate past harm with an ongoing attack | F12, F14–F16 | Imminence disputed |
| R33 | C | Test public authority and duty | Compare ordinary prohibition with possible institutional failure | Assume emergency automatically removes duty | F11, F16 and labeled institutional assumption | Extent of collapse unknown |
| R34 | C | Reverse the actor under the same principle | Apply equivalent uncertainty to Grey Worm acting against Jon | Change the standard only because the actor changed | R30 maxim, F13/F16; explicit hypothetical | Analogy has limits |
| R35 | C | Harm: estimate risk at the time | Explain severity, timing and qualitative likelihood | Use hindsight or fabricated precision | F11–F15 | No calibrated probability |
| R36 | C | Compare options short of killing | Assess each option's prospects, delay and failure using R27 | Claim no option or supply a single empty analysis | F11, F15, F16; structured alternatives | At least one entry cannot prove completeness |
| R37 | C | Consider harms created by the killing | Explain plausible retaliation, instability or damage to norms and governance | Count only harms possibly avoided | F11, F17; labeled scenarios | Consequences speculative |
| R38 | C | Assess liberty and long-term welfare | Weigh liberation against concentrated force and fear of dissent | Equate military success with liberty | F11–F14, F18 | Future welfare uncertain |
| R39 | C | Compare protective general rules | Consider competing rules when checks fail and effects on everyone | Let a guessed death count alone decide | Harm profile, F11/F12/F16; explicit assumptions | No proven optimal rule |
| R40 | C | Power: distinguish consent and force | Assess collective support versus coercion | Infer consent solely from command | Power profile, F11–F14 | Public consent incomplete |
| R41 | C | Assess the political cost of unilateral violence | Explain both preventive aim and exclusion of others | Assume a beneficial aim resolves the method | F12, F15, F16 | Prevention hypothetical |
| R42 | C | Identify whose agency remained | Name affected groups and opportunities for dissent or renewal | Mention “politics” without explaining anyone's freedom | F12–F16; label inferences | Record does not speak for all groups |
| R43 | C | Examine independent judgment | Distinguish Tyrion's influence from Jon's own inquiry | Treat a warning as proof of obedience | F13, F15, F17 | Inner reasoning inaccessible |
| R44 | C | Account for individual responsibility | Distinguish commander, adviser, soldier, lover and killer, including overlapping roles | Substitute a slogan or excuse obedience automatically | F11–F17 and relevant role limits | Roles do not establish guilt by themselves |
