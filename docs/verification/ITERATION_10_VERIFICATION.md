# Iteration 10 · Product refinement and release readiness

**28 December 2026 · PARTIAL.** Both configurations completed locally on the same freeze. Academic acceptance remains open: the semantic reviewer accepted unsupported reasoning. Deployment and publication were excluded. The decision belongs to the student.

[Owner plan](../iterations/10-product-release-readiness.md) · [Specification](../../SPECIFICATION.md) · [Rubric](SEMANTIC_RUBRIC.md) · [Calibration](EVALUATOR_CALIBRATION.md) · [Audit history](../audit/AUDIT_INDEX.md) · [Guide](../USER_GUIDE.md) · [Deployment](../DEPLOYMENT.md)

## Acceptance checklist and sources

The owner committed Iteration 09 as `fb0d51ec35f905ba3008faaff04e1701a90d3169`, then the plan as `f5593587246cc3c21a4b121957c2f629cd5ad2d9`. Pre-run status showed only `## main...origin/main`. OpenCode checked the committed plan and worked in that tree, including the explicitly authorized frontend and tests. Earlier Codex and Antigravity contributions and the uncertainty of early records remain as documented. No Git writes or release actions.

The private reference index was refreshed and hashes checked: 17 unique references, 231 slides, 186 notes sections and 101 PDF pages. Reused Markdown and consulted original Session 4 slide XML for visual structure. Two personal files remained outside conversion. The course pack and slides stay private.

| Authority | Acceptance check | Result |
|---|---|---|
| Mandatory, Session 4 slides 7–8 and notes | D1: user supplies agreed record; accept the unchanged template, reject other inputs before calls | PASS locally |
| Mandatory, same; Session 6 slide 9 | D2: four isolated advocates before any judge; each judge has all four in identical order and no peer ruling | PASS on completed panels; failed barrier also observed |
| Mandatory, same; Session 7 slide 16 and notes | D3: all assigned outputs and substantively supported reasons, admissions and doubts | PARTIAL; see R01–R44 |
| Mandatory, Session 4 slide 8 | D4: three separate simultaneous opinions; no collective decision | PASS locally, Chrome and AppTest |
| Mandatory, same | D5: visible failures without fabricated replacements | PASS locally; real blocked advocacy, partial simulations and historical bundles |
| Mandatory, slides 8 and 13 | D6: working hosted app and public repository with audit history | BLOCKED; no publication or independent URL checks |
| Professor guidance, Session 4 slides 14–24 and notes, Session 7 slides 6 and 16 | Legible hierarchy, user tasks, inspect evidence and failure paths; compare substantive claims with sources | Browser and engineering inspection done; independent novice evaluation pending |
| Course context, Session 8 slides 19–20 and Session 9 slides 13, 17, 25 | Revisit verification, delivery and revised deadline | Final due **29 December 2026, 23:55 IST**; delivery unverified |
| Owner decisions | One app; four sections; shared conditions; only participant routing differs; human final assessment | Local workflow verified; one real failure retained |
| Engineering safeguards | Preflight, cost reservations, bounded repairs, strict file inspection, separate access and one-use private permit | Tested locally; production access, retention, rights and provider limit need owner action |

The course permits authorized episode evidence. There is no separately verified supplemental entry in this build. F11–F18 remain the registry. Profile concessions and the premises of open questions cannot add facts.

## Defects, changes and residual risk

| Requirement and observed defect | Component and focused action | Regression and observation |
|---|---|---|
| R02, R14–17, R21, R26, R29: Iteration 09 used real citations for stronger claims about speech, intent, institutions and the warning | `evidence.py`, `prompt_builder.py`, common and reviewer prompts: explicit unknowns, point-to-source comparison, assigned role tasks | `test_iteration10.py` checks the source projection in seven requests. Live V2 caught access to the speech and certainty in a closing. Both panels still overstate premises. |
| R03, R04, R08–10, R30–44: generic opposition, certainty about other paths, missed accountability | Distinguish observed premise, interpretation, counterargument and reversal; direct Kant to both groups and Arendt to named choices | `test_calibration10.py`, scoped Q44 repair; V2 differentiates individual actions, V1 remains defective. |
| R27, ENG-06: command missing on 14 first-attempt records and time placeholders on seven across four earlier starts (categories overlap) | Option-specific schema guidance for feasibility, time, command, sources and failure cost | V2 Kant needed one scoped repair for command and citation. All four completed Grey Worm/Mill submissions had five separate entries. Some assume certain failure. |
| ENG-09/10: false rejection, unrelated changes, repeated evaluation, punctuation and malformed responses | Retain pre-existing narrow trailing-citation handling, scoped reconstruction, duplicate/repeated-candidate stops and two repairs; reject duplicate JSON keys; preserve attempt history | `test_iteration09.py`, `test_iteration10.py`, `test_dual_version.py`; 11 scoped patches across three starts. V1.1 contradictory reviews stopped without approval. |
| ENG-14: incomplete receipts, overspend or ambiguous retry, credentials | Exact trusted endpoint, billing hold on unreceipted production transport, incomplete tokens or costs, over-reservation and completion overrun. Unknown cost retains reservation | Synthetic controls and captured receipts. A reported overrun is detectable only after spending. Concurrent calls already sent cannot be withdrawn. |
| D1/D4/D5, ENG-20/21: scattered controls, stale results and failure visibility | Seven sidebar pages became four sections, active provenance, role-state progress, evidence beside each point, isolated downloads and explicit historic inspection | AppTest, CDP and browser checks below. Corrected missing failure label, pre-script extension exception and desktop column alignment. |
| ENG-22/23: missing assets, shared disk and billing | Early provisioning screen, private manifest, session roots, inline hosted downloads, live permit, local cooldown and server binding guard | Isolated install, two hosted contexts, mock double-click, access and concurrency tests. Single-process boundary. No automatic resumed judging; recovery inspects finalized bundles. |

## Matched local verification

Freeze `270f523237e87147066f36ac24534995c39a60c46467720bddb96dc4ab4949df`; implementation `c63d725843424882fc64a2aa41abe34336204d73e010f86f37af0896f671b8fe`; case `2a87ba5a62bd930b48cc76a9d46810337c792dd3723c9ea0f17f443f516c33d0`. A private manifest covers code, prompts, case, profiles, schemas, role prompt bases, requirements, Streamlit configuration and settings. Captured requests were checked against the assigned role, exact common inputs, ordered accepted advocacy and reviewer inputs. All 52 execution responses met their requested wire schemas. Returned model IDs matched. Accepted submissions matched the positive reviewer captures and finalized bundles. Within-run judgment-input hashes begin `b93bd3e19ccf` (V1.2) and `0c1a00190f0c` (V2.1). Advocacy differs between runs.

V1: `google/gemini-3.1-flash-lite` for all seven. V2 in Jon, Tyrion, Daenerys, Grey Worm, Kant, Mill, Arendt order: `google/gemini-3.1-flash-lite`, `openai/gpt-4.1-mini`, `google/gemini-2.5-flash-lite`, `openai/gpt-6-luna`, `openai/gpt-4o-mini`, `openai/gpt-5-mini`, `openai/gpt-6-luna-pro`. Shared reviewer `google/gemini-3.5-flash`, enabled. Limits: two content repairs, two separate evaluator corrections, 50 requests, 4,000 completion tokens per call, 90 s timeout, concurrency three, USD 0.50 per execution. No provider fallback.

| Start and ID | State | Seconds | Generation / review | Input / completion / included reasoning tokens | Peak completion | USD |
|---|---|---:|---:|---:|---:|---:|
| V2.1 `20261228T154051Z-f9fe1b215f` | COMPLETED | 81.473 | 11 / 9 | 193663 / 22695 / 4473 | 2808 | 0.216691705 |
| V1.1 `20261228T154307Z-a4c7a24d48` | FAILED | 20.082 | 5 / 6 | 68945 / 9546 / 754 | 1694 | 0.105359025 |
| V1.2 `20261228T154441Z-4c07db7965` | COMPLETED | 41.560 | 13 / 8 | 179355 / 16927 / 1109 | 2133 | 0.178338450 |

- V2.1: 4/7 accepted first attempt. Jon repaired his closing; Tyrion corrected an invalid fact ID then speech attribution; Kant repaired two option entries. Daenerys, Grey Worm, Mill and Arendt passed initially.
- V1.1: 2/4 accepted first attempt. Jon and Daenerys retained. Tyrion corrected a citation. For him and Grey Worm the reviewer rejected institutional certainty and inferred motive respectively while marking every check supported. The same contradictions recurred on correction. Both evaluations became unavailable. Three judges skipped; no rulings. The retained advocacy still includes unsupported certainty and claims about authority.
- V1.2: 2/7 accepted first attempt. Jon corrected the opposition citation. Tyrion corrected claim classification and a forecast in his reply. Kant, Mill and Arendt repaired one reason, Q39 and Q44 respectively. Daenerys and Grey Worm passed initially.

First-attempt acceptance **8/18** across starts, excluding skipped roles. Last iteration's four starts had six first-attempt passes across 25 started roles. Different samples and stochastic outputs preclude a reliability claim. Both completed panels had seven positive final reviews. Neither meets full substantive acceptance.

### Individual judicial findings

| Panel | Duty and Right | Harm and Liberty | Power and Responsibility |
|---|---|---|---|
| V1.2 | **NOT JUSTIFIED**. Private force and public duty; missing protected persons in Q31. Direct ongoing danger could change the assessment. | **JUSTIFIED**. Prevention of harm; immediate certainty and institutional collapse exceed the evidence. Abandoning the campaign and accountability are the stated reversal conditions. | **NOT JUSTIFIED**. Collective action; overstates the disappearance of political agency. An unavoidable emergency could change the assessment. |
| V2.1 | **NOT JUSTIFIED**. Public process; weak universal test and incomplete defense-of-others analysis. Unavoidable imminent killing is the stated doubt. | **NOT JUSTIFIED**. Uncertain timing, alternatives and long-term liberty. Misattributes weapon status to F16. Immediate unavoidable slaughter could reverse it. | **NOT JUSTIFIED**. Shared political judgment, uncertainty and personal responsibility. Remaining practical avenues for dissent need development. Imminence and necessity could reverse it. |

## Requirement review

Engineering inspection of the completed candidates against the private originals, [rubric](SEMANTIC_RUBRIC.md), visible fields, claims, assigned answers and option rows. **M** met in this inspection; **P** partial or insufficiently developed; **D** material defect. A D can reflect one counterexample among otherwise adequate fields. No independent human grading. R11–18 assess use; canonical input preservation passed separately. R19–24 concern panel coverage. V1.1 was incomplete and receives no inferred judicial results.

| ID · field or source | V1.2 | V2.1 |
|---|---|---|
| R01 positions | P · all reasoned; Jon assumes marked victims | P · clear sides; Tyrion assumes necessity |
| R02 three points | D · Tyrion changes the speaker of the plea | D · Daenerys asserts collapse from an open question |
| R03 challenge and reply | D · Grey Worm answers self-defense more than protection of others | P · Grey Worm tests necessity; defense assumes no viable process |
| R04 material doubt | P · Grey Worm shifts to a personal threat | M · changed premises and effects identified |
| R05 closing | D · within 44/54/53/55 words; Tyrion asserts inevitability | D · within 44/76/30/54; Tyrion treats restraints as tried |
| R06 verdict | M · three eligible literal values | M · three eligible literal values |
| R07 applied principle | P · Mill conditions his principle on assumed collapse | P · Kant repeats a process requirement despite his emergency doubt |
| R08 supported reasons | D · Mill assumes the campaign's outcome | D · Kant asserts available alternatives went unexplored |
| R09 judicial reply | D · Arendt presumes destruction of institutions | P · Kant misstates the objection in his reply |
| R10 reversal | P · Arendt strengthens the case without clearly reversing | M · each identifies a material emergency condition |
| R11 command | D · Grey Worm invents immediate military presence | D · several speakers infer automatic protective action |
| R12 surrender | M · chronology and civilian losses retained | M · continued attack and civilian harm recognized |
| R13 observations | D · Jon conflates direct killing and prisoner executions | P · Tyrion upgrades authority to specific orders |
| R14 announcement | D · Mill treats mass destruction as the announced aim | D · Jon turns plans into stated mass violence |
| R15 warning and plea | D · Tyrion assigns Jon's appeal to himself | D · Jon changes perceived refusal to explicit rejection |
| R16 meeting | P · no attack recognized; weapon status needs separation | D · Mill attributes an unarmed killing to F16 |
| R17 bonds and claim | D · certain motivation and claimed subsequent lack of gain | D · Daenerys asserts fear; Grey Worm preserves disavowal |
| R18 earlier acts | P · Daenerys cites achievements but minimizes tension | M · Grey Worm and Mill recognize good and harm |
| R19 urgency | D · defense and Mill invent immediacy | P · Mill distinguishes timing; defense overstates it |
| R20 necessity | D · Mill infers futility from command | P · competing risks examined unevenly |
| R21 institutions | D · Jon and Mill treat collapse as fact | D · Jon and Daenerys assume collapse |
| R22 motivation | D · Arendt assumes Jon accepted a binary choice | P · Arendt preserves uncertainty; Daenerys overclaims |
| R23 proportion | D · speculative cost compared with certain prevention | P · severe possible costs stated; relative weights thin |
| R24 responsibility | P · prisoner concession deflects its implication | P · individual responsibility clearer than impact of earlier losses |
| R25 decision time | D · Jon and Daenerys assert subsequent effects | D · defense assumes access to speech or immediate preparations |
| R26 forecasts | D · certain timing, reaction and prevention | D · guaranteed suppression and automatic military defense |
| R27 options | D · guards, obedience, immediate response assumed | D · Daenerys guarantees reprisals; Mill speculates about last opportunity |
| R28 balance | P · achievements and tyranny juxtaposed | M · earlier freedom assessed alongside later coercion |
| R29 grounding | D · institutional absence and guards unsupported | D · attributed motive, institutional collapse and weapon claims |
| R30 maxim | P · generalizes but changes scope of actor | D · repeats authority rule without universal test |
| R31 respect | D · omits persons at risk | D · treats sovereign status as central, omits threatened people |
| R32 defense | D · limits analysis to attack on Jon | P · mentions speculative danger without testing third-party defense |
| R33 authority | P · conditional in reasons but limited comparison | P · asserts continued duty with little explanation |
| R34 reversal | M · same private-prediction test | M · consistent rejection under equivalent uncertainty |
| R35 risk | D · unsupported imminence | M · severity, plausibility and unknown timing distinct |
| R36 comparison | D · assumes all five fail | P · separate options but little relative comparison |
| R37 new harms | D · certain prevention overwhelms speculative harms | M · retaliation, instability and norms considered as risks |
| R38 liberty | P · broad characterization with limited long-term analysis | M · earlier freedom contrasted with coercion and participation |
| R39 general rules | P · competing rules, little attention to abuse | P · exhaustion favored without fully testing cost of delay |
| R40 consent | D · absence of genuine consent asserted | M · distinguishes collective support from coercive command |
| R41 political cost | D · universal elimination of politics | P · prevention tested, exclusion clearer in reasons than answer |
| R42 remaining agency | D · no chance of renewal asserted | P · affected groups identified; concrete remaining choices thin |
| R43 independent judgment | D · assumes adopted framing; neglects inquiry | M · inquiry and influence both considered |
| R44 personal choices | D · collective collapse asserted; advisory profile and oath substitute for distinct responsibilities | P · separates four actors and two roles for Jon, but trust and adviser's responsibility need qualification |

Profile review: V1 Jon's admissions coexist with certainty; Tyrion adds personal history as if established; Daenerys minimizes acknowledged harms; Grey Worm separates his own executions from their relevance. V2 Jon invokes unproven necessity, Tyrion contradicts his own uncertainty concessions, Daenerys shifts between personal and third-person claims and misidentifies whose power inhibits dissent in the audit. Grey Worm most clearly labels his profile-only concessions. Admission markers alone carry no substantive credit.

Totals across requirements: V1.2 **3 M / 12 P / 29 D**; V2.1 **12 M / 17 P / 15 D**. These counts describe engineering findings on this sample. They cannot rank models or decide the case.

## Browser and installation

**Automated checks:** Windows, project `.venv`, Python 3.13. `pip check` clean. Final `python -B -m pytest -q -rs --tb=short --show-capture=no -p no:cacheprovider` with an isolated test directory: **399 passed, 1 skipped, 22 subtests passed, 0 failures in 42.59 s**. Backend-absent fallback skipped with the backend installed. Includes integration, adversarial, contracts, scope, credential, concurrency, Windows storage and P4–P6 regressions. Earlier focused failures were the missing FAILED label and Streamlit's extension deserializer raising before application validation. Both corrected and rerun. `main.py --mode mock --version v1` and `v2` each completed four advocates and three judges. Seven historical Iteration 08/09 bundles reopened, including three partial and one failed. All three new bundles passed independent storage checks and AppTest inspection.

**Fresh installation:** installed 53 distributions from both requirements files via `pip install --target` and binary wheels in a private temporary directory. A separate source export (runtime, tests, schemas, prompts and configuration) ran under the existing Python interpreter with `-S`, that directory on `PYTHONPATH` and no existing site-packages. Streamlit 1.65.0, OpenAI 2.54.0 and Pydantic 2.14.4. Missing files blocked CLI and presented setup guidance in AppTest. After copying ten authorized assets, both CLI mock versions, inspection and an AppTest run succeeded. The temporary source copy was removed. A separate private hash inventory was checked with the deployment command. This was an isolated package installation on the same machine. A new machine, independent clone, hosted mount and a full suite under those new wheels remain unverified.

**Browser:** Chrome 159.0.8154.113 driven locally by Playwright from disposable tools. Direct launch attempts exited early; automation through the installed Chrome channel succeeded. The initial browser installer command timed out; no global environment changes. At 1440, 1280, 768 and 390 CSS pixels, checked case, completed mock, arguments, judgments and evaluation, the two genuine completed panels and the failed start through explicit inspection. No measured horizontal page overflow, sampled clipped text or Streamlit exceptions. All three desktop verdicts aligned at the same vertical position after adjusting heading space. At 768 and 390 they stacked. A historic partial panel retained two verdicts at all four widths and exported a withheld Mill report.

The browser also exercised keyboard focus traversal, version selection with keyboard and pointer, bad JSON blocking, template download and reupload, mock double-click, refresh to empty, snapshot download, separate opinion Markdown contents and two isolated hosted-mode browser contexts with inline downloads. AppTest covered absent configuration, live confirmation reset, wrong files, failure reasons including simulated timeout/authentication/budget/malformed response, unavailable review and referral, staged inputs, retained uploads and active identity. Role-state callbacks were checked programmatically. Paid runs used the private controller; no paid Start action was invoked through the browser. No physical mobile device, remote service, screen reader, independent novice or complete accessibility certification.

## Spending, privacy and handoff

`git diff --check` passed with Windows line-ending warnings. Local links and anchors in changed Markdown resolved; ordered R01–R44 and D1–D6 coverage checked. A targeted scan of the changed files found no credential patterns or private machine paths. No tracked private packs, slides, run directories or `.env` were found. This limited scan cannot certify the full Git history. Streamlit 1.65.0 emitted a deprecation warning for `components.v1.html` during hosted inline downloads. They worked in Chrome. Recheck the replacement iframe API and session isolation before changing the pin.

The provider key allowance was independently refreshed at USD 2.868389645. Verified current catalog parameters and retained all assignments. The controller reserved USD 0.50 per start, preserving the second version's allowance. Delayed balance reporting blocked further calls until exact reconciliation. No blocked preflight counted as a start. After three starts, each separate diagnostic reserved USD 0.09 with one allowed request. The [five probes](EVALUATOR_CALIBRATION.md) cost USD 0.087105000. The 52 execution requests cost USD 0.500389180. **57 requests, 478991 input and 52675 completion tokens, USD 0.587494180 total**. Provider key remaining **USD 2.280895465**; difference zero. Unused iteration ceiling **USD 0.412505820**. V1 used 2/2 starts, V2 1/2, diagnostics 5/6. Paid activity closed. No carry-forward authorization.

All execution logic, prompts, schemas and UI still match the verified freeze. Additional tests, the configuration example and documentation are outside that fingerprint. Retain `runs/iteration10-f559358/` privately, including the freeze, three original bundles, six individual reports, wire records, ledger entries and labels. Preserve previous audits. Never upload these directories to a public host. A reviewer's own inspection is needed for substantive acceptance. The [runbook](../DEPLOYMENT.md) covers protected access, retention, single-server assumptions, actual provider caps and recovery. No Git changes were staged or committed. Stop before Iteration 11 for owner review.
