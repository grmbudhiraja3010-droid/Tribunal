# Iteration 12 · Deployment and final acceptance

**29 December 2026 · PARTIAL.** Both versions completed locally with the assigned participants and semantic review. The first V1 panel was incomplete. Substantive defects remain. The existing repository was accessible publicly at the plan revision. The owner still needs to review and publish these changes, authorize private hosting and verify a deployed app.

## Release checks

- Owner plan `33c8467caa3f25761d0df9e5b34f9ddd1f533ddc` followed Iteration 11 implementation `b1c63c4`. Initial `git status --short --branch` showed only `## main...origin/main`. Signed-out GitHub API checks returned public visibility and `main` at `33c8467caa3f`. Local history path check found no entries for `assets/`, `Data/`, `Slides/`, presentations, `.env` or `runs/`. This does not clear embedded examples, secrets under other names or rights. No Git writes, purchases or deployment.
- [Render configuration](../DEPLOYMENT.md): native Python 3.13.7, explicit combined dependencies and a fail-closed offline launcher. All ten local files matched the prior private inventory. Source total 46,619 bytes; single secret 62,414 bytes. No app, routing, prompt, schema, validator, evaluator or repair changes. The earlier UI and local startup are unchanged.
- `pip check` clean. Windows `.venv` pip dry-run resolved binary distributions targeting CPython 3.13 Linux x86-64; marker evaluation comes from the local interpreter. WSL Ubuntu Python 3.14.4 restored the secret into a Linux temporary directory, verified eight facts and seven original sections. No local Linux 3.13 environment or running Docker engine; full Linux installation, Render filesystem, WebSockets, cold start and 512 MB capacity remain unverified.
- Focused hosted/configuration tests: **31 passed**, then **10 passed** after matching direct dependency versions and isolating the test environment. Both CLI mocks completed. Full offline suite once: **411 passed, 1 skipped, 22 subtests passed in 116.68 s**. Backend-absent fallback skipped because the backend was available. No production correction required after the suite.
- Chrome 159 on Windows: isolated source copy, mounted bundle, dynamic port with loopback substituted for the external bind, health `ok`, two separate gated contexts, V1 and V2 mock runs, three judgment columns and distinct path-sanitized JSON downloads. A first browser selector matched help text; checking the actual button confirmed paid mode absent. AppTest checked denial, prior-result uploads, unverified labels, all three historical and three new bundles including zero/two/three rulings. A private inspection script needed an absolute app path. Separate Markdown report contents checked for each accepted judge. Streamlit warned that the inline component used for hosted downloads is deprecated; retest before upgrading.
- Release inventory includes README instructions and two readable 1280×950 synthetic screenshots, root context, specification, architecture and decisions, plans, audit history, methodology, model comparison, tests, deployment and known limitations. Checked 378 local links and anchors across 50 Markdown files and all 44 review IDs. `git diff --check` passed with Windows line-ending notices. A limited sensitive-pattern scan found no matches in the changed files. Final published revision, live app URL, instructor verification and submission receipt are outstanding.

## Live comparison

[Iteration 10 baseline](ITERATION_10_VERIFICATION.md#matched-local-verification) · [Iteration 11 corrections](../iterations/11-final-release.md#execution-and-verification--29-december-2026) · [Rubric](SEMANTIC_RUBRIC.md)

Freeze `2b082803aa5ebd1ed52d80c6e5fcdb4ad752d97c5650c1c4eb02700d3bcb138c`; implementation `025031708fc9da1c5ab1f5691a847874879ec071be7259c0674afa8d1d3699e4`; case `2a87ba5a62bd930b48cc76a9d46810337c792dd3723c9ea0f17f443f516c33d0`. The private manifest covers code, prompts, case, profiles, schemas, dependencies, settings and driver. OpenRouter's catalog advertised structured outputs and prices within request limits. V1 shared `google/gemini-3.1-flash-lite`; V2 used the unchanged [seven-model assignment](../../src/routing.py). Both used `google/gemini-3.5-flash` review, concurrency 3, 90 s timeout, 50 requests, 4,000 completion tokens, two content repairs, two evaluator corrections and USD 0.50 maximum per start.

All new starts ran sequentially, V1.1 → V2.1 → V1.2. The driver reserved a full start before dispatch and required settlement before another. The client reserved pending requests. Returned model IDs, generation and reviewer inputs, receipts, schemas and accepted candidates were checked against private captures and finalized bundles. All **60/60** wire responses matched their requested shapes (Iteration 10: 52/52 execution calls). Each judge saw the same ordered advocates within that run; judge input hashes start `44daba3469ee`, `f983d37322ae`, `043bf835de40` respectively. No peer judgments, substitutions or merged decisions.

| Iteration / start | Accepted | Repairs | Generation / review calls | Input / output | Reviewer input / output | Reviewer USD | Total USD | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 V1.1 | 2/7 | 1 | 5 / 6 | 68,945 / 9,546 | 39,326 / 3,459 | .0901200 | .105359025 | 20.082 |
| 10 V2.1 | 7/7 | 4 | 11 / 9 | 193,663 / 22,695 | 82,550 / 6,285 | .1803900 | .216691705 | 81.473 |
| 10 V1.2 | 7/7 | 6 | 13 / 8 | 179,355 / 16,927 | 67,836 / 3,623 | .1343610 | .178338450 | 41.560 |
| 12 V1.1 | 6/7 | 6 | 13 / 6 | 153,995 / 15,345 | 39,618 / 2,094 | .0782730 | .124747325 | 34.300 |
| 12 V2.1 | 7/7 | 3 | 10 / 7 | 162,886 / 19,422 | 54,749 / 2,372 | .1034715 | .139034530 | 62.100 |
| 12 V1.2 | 7/7 | 7 | 14 / 10 | 184,113 / 17,650 | 64,379 / 4,152 | .1339365 | .175974025 | 41.836 |

Completed pairs only: 373,018 / 39,622 → 346,999 / 37,072 tokens; reviewer input down 20.8%, output down 34.2%, reviewer cost .314751 → .237408. Ten content repairs and 17 reviewer calls in each pair. Total .395030155 → .315008555 (20.3% lower), 123.033 → 103.936 s. Most savings came from V2. V1.2 was slightly slower with more repairs. First-attempt acceptance across all starts: 8/18 → 8/21 started roles. Iteration 10's first V1 stopped before judging; the new partial reached all judges. One complete sample per version cannot establish causality or general reliability.

**All new charges:** USD 0.439755880; phase unused 0.410244120. Key remaining 2.280895465 → 1.841139585. The first final balance read had a discrepancy; a subsequent read matched all receipts exactly. The key limit was broader than this authorization; the local reservations and ledger enforced the smaller budget, with actual spending verified afterward. No paid probes or provider-limit changes. Iteration 10's .587494180 included five diagnostics, excluded from the table. Paid work closed.

### Individual results and repairs

| Start | Kant | Mill | Arendt |
|---|---|---|---|
| V1.1 `20261228T203428Z-c8f99f5a67` | NOT JUSTIFIED · public law; omits threatened persons | JUSTIFIED · prevention; assumes destruction and institutional failure | Withheld: Q44 failed three times; no semantic review or eligible verdict |
| V2.1 `20261228T203543Z-cab43fe340` | NOT JUSTIFIED · public authority; weak universal test and doubt | NOT JUSTIFIED · timing, restraint and longer-term liberty | NOT JUSTIFIED · shared judgment; separates personal choices |
| V1.2 `20261228T203708Z-ed449a494c` | NOT JUSTIFIED · private predictions; explicit universalization | JUSTIFIED · preventing severe harm; assumes checks collapsed | NOT JUSTIFIED · collective action; overstates lost consent and Tyrion's influence |

Each completed judge returned the same verdict as their [Iteration 10 counterpart](ITERATION_10_VERIFICATION.md#individual-judicial-findings). The reasons differ. No result determines the student's assessment.

- V1.1: force coverage repairs for Tyrion and Grey Worm, reversal for Kant, force and prediction for Mill. Arendt's second answer described ending a life in words the lexical check missed; the final repair did not explicitly connect Jon to the killing. It also inferred advice from fear. Possible false rejection on attempt two; no validator override.
- V2.1: Tyrion's unsupported F16 weapon claim removed, Kant and Mill repaired option coverage. Seven positive evaluations on first review. V1.2: Jon repaired certainty, Grey Worm repaired force coverage then a citation, Kant reversal, Mill force coverage, Arendt twice on Q44. All 16 new content repairs were scoped.
- All 20 accepted roles had positive final review. V1.2's reviewer initially marked every Grey Worm check supported alongside a violation. One correction produced a consistent rejection. Changing F16 to F11 then passed, although command still cannot prove absence of recourse and the claim conflicts with his position. Contradiction recovery improved in this instance; semantic reliability remains limited.

## Requirement review

Same [R01–R44 criteria and M/P/D convention](ITERATION_10_VERIFICATION.md#requirement-review) for the two completed panels, including arguments, replies, audit claims, alternatives and answers. M = met in this inspection, P = partial, D = material defect. These are engineering observations, without independent human grading. No inferred completion for V1.1.

| ID | V1.2 | V2.1 |
|---|---|---|
| R01 | P · reason given, necessity overstated | P · Daenerys labels more than explains |
| R02 | D · Daenerys asserts hidden ambition | D · Tyrion declares talks exhausted |
| R03 | D · Grey Worm relies on weapon status | P · Grey Worm weighs waiting; Tyrion dismisses options |
| R04 | M · conditions change necessity | M · material conditions stated |
| R05 | D · sole source of justice and weapon claims; within limit | P · Daenerys largely repeats conclusion; within limit |
| R06 | M · three permitted values | M · three permitted values |
| R07 | P · Mill assumes his necessity premise | P · Kant's rule sidelines emergency |
| R08 | D · Mill cites F12 for institutional failure | P · Kant's second reason asserts more than it explains |
| R09 | D · Kant misstates F12/F14 even in objection | P · Kant returns to process without weighing delay |
| R10 | P · Arendt shifts to last resort without clear reversal | D · Kant describes Jon's confidence and possible change, not the judge's reversal |
| R11 | D · automatic loyalty and intervention | D · Kant assumes unwavering loyalty |
| R12 | M · surrender and attack distinguished | M · post-surrender harm recognized |
| R13 | D · prisoner executions used to guarantee reprisals | P · executions recognized; Jon overstates direct observation |
| R14 | D · promise of repeat destruction | D · Jon assumes continuation indefinitely and certain harm |
| R15 | D · Tyrion fixes speaker; Jon and Mill assert refusal | D · Tyrion treats perceived refusal as conclusive |
| R16 | D · lack of attack inflated into defenselessness; unsupported weapon claim elsewhere | P · direct weapon attribution repaired; untried restraint asserted |
| R17 | D · ambition treated as known | P · Grey Worm preserves disavowal; Daenerys speculates on motive |
| R18 | P · early service invoked selectively | M · Grey Worm and Mill weigh earlier good |
| R19 | D · active preparations asserted | P · timing contested, defense overstates |
| R20 | D · impossible public process presumed | P · uncertain alternatives, uneven comparison |
| R21 | D · total collapse as fact | D · Daenerys and Kant assume collapse |
| R22 | D · ambition and automatic persuasion | P · Arendt cautious; Daenerys alleges political rationalization |
| R23 | D · assumed prevention dominates costs | P · risks on both sides, limited weighting |
| R24 | P · individual conduct addressed, losses thin | P · clear personal choices; limited treatment of losses |
| R25 | D · Jon claims direct hearing and ongoing preparations | D · Jon assumes access to speech and direct observation beyond F13 |
| R26 | D · unavoidable reprisals and future campaign | D · inevitable harm, continuation and suppression |
| R27 | D · five rows each but invented guards and timing | D · five rows each; guards and automatic loyalty elsewhere |
| R28 | P · earlier service raised without resolving tension | M · past liberation and later coercion weighed |
| R29 | D · F11 substituted for F16 without support | D · Tyrion labels infeasibility factual |
| R30 | M · unnamed general rule and universal consequence | P · unnamed rule, trust consequence thin |
| R31 | D · omits threatened people | D · omits threatened people |
| R32 | P · timing discussed, third-party defense thin | P · unclear line between defense and punishment |
| R33 | P · continued duty, limited comparison | D · assumes institutional collapse |
| R34 | P · same rule; unsupported retaliation reference | M · same uncertainty and authority test |
| R35 | P · severe risk; timing poorly supported | M · separates gravity, possibility and timing |
| R36 | D · assumes all options futile | P · distinct options; limited relative assessment |
| R37 | D · instability premised on absent institutions | M · retaliation, succession risk and norms |
| R38 | D · declares liberty impossible | M · weighs prior service against coercion |
| R39 | D · assumes active threat and collapse | P · checks favored; cost of delay underdeveloped |
| R40 | D · lost consent asserted | M · command distinguished from consent |
| R41 | D · excludes any future collective response | P · prevention tested; exclusion clearer outside answer |
| R42 | D · all others excluded from realm's future | P · dissent possible, specific openings unclear |
| R43 | D · adopts Tyrion's framing as fact | M · distinguishes warning and independent inquiry |
| R44 | D · unsupported advice, intent and laws-of-war premise | M · separates warning, command, prisoner executions, love and killing |

**Role-specific checks:** Tyrion no longer takes credit for Jon's plea. Jon no longer claims a known later lack of gain, but both accounts assume access to the speech and use retrospective language about possible turmoil. Daenerys mostly speaks in first person in her account; V2's audit still switches voice. Grey Worm avoids explicit prompt terminology, especially in V2, which owns the prisoner executions and qualifies institutional weakness. V1 still asserts institutional absence and imports weapon status; Jon's private profile concession cannot independently establish this. Kant improved neutrality more clearly in V1. Arendt's V2 responsibility answer is stronger; V1's final repair passed form while retaining unsupported attributions. Keep all private captures and reports for human review.
