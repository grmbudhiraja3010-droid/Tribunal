# Requirements traceability · 29 December 2026

**Current:** [Iteration 16](../iterations/16-credit-compatibility.md) covers restricted-key compatibility offline. [Iteration 15](../iterations/15-final-usability-and-live-fix.md#execution-and-diagnosis) covers separate result navigation. [Iteration 14](../iterations/14-protected-live-execution.md#execution-and-verification) covers persistent approved snapshots. See [R01–R44](ITERATION_12_VERIFICATION.md#requirement-review) for genuine panel evidence and unresolved substantive issues.

Map the [specification](../../SPECIFICATION.md) to observed behavior. PASS is scoped to the stated check. PARTIAL indicates incomplete coverage, FAIL a demonstrated defect, UNVERIFIED missing evidence. P1–P8 and historical R ratings come from the [initial audit](../audit/OPENCODE_INITIAL_AUDIT.md). [Iteration 03 verification](ITERATION_03_VERIFICATION.md) updates D5/E9/E10/E12 in the tested Windows environment. E13 remains UNVERIFIED. [Course status](../COURSE_COMPLIANCE.md) covers deadlines and D1–D6. [Iteration 10](ITERATION_10_VERIFICATION.md) records the matched freeze, browser checks and release limits.

## Professor and workflow

| ID | Status | Evidence | Remaining verification |
|---|---|---|---|
| PROF-01 | PASS (offline) | D1, P3; `test_charge_sheet_and_states.py` and `app.py` | Repeat upload on deployed build |
| PROF-02 | PASS (live execution) | D2, P1; both panels delivered isolated requests after the barrier | Substantive review under PROF-04 |
| PROF-03 | PARTIAL | D3, P2; advocate schema and validators | R01–R05, substantive concessions and support |
| PROF-04 | PARTIAL | D3, P2; judge schema and question checks | R06–R10 and framework-specific reasoning |
| PROF-05 | PASS (local) | D4; three live judgments in each completed version, separate exports in AppTest | Hosted layout |
| PROF-06 | PASS (offline) | D5, P4–P6; retained upload across all pages, failed download payload, partial peers, Windows failure and reopen tests | Repeat on authorized deployed build |
| PROF-07 | PARTIAL | D6; public GitHub API confirmed plan `56d4d06`; Linux launch and health passed locally | Obtain permissions; verify delivered revision and instructor access to deployed app |
| PROF-08 | PARTIAL | Local log and tracked files in [index](../audit/AUDIT_INDEX.md) | Confirm delivered revision, reviewer access and first build evidence |
| PROF-09 | PARTIAL | Seven-stage index; early records retrospective | Preserve missing early provenance explicitly |
| PROF-10 | PARTIAL | [Earlier design review](../qa/DESIGN_SPEC_AND_USABILITY_REPORT.md); P3 and [Iteration 11 Chrome and AppTest checks](../iterations/11-final-release.md#usability-and-release) | Independent novice use and remote hosting remain unverified |
| PROF-11 | PARTIAL | [SDK interception](../../tests/unit/test_dual_version.py), [same-app switch](../../tests/integration/test_dual_version_ui.py), live one/seven identities and complete panels in Iterations 10 and 12 | Hosted access and independent review pending |

## Case record

Use the [44 individual acceptance rows](SEMANTIC_RUBRIC.md) with the [original 44 assessments](../audit/OPENCODE_INITIAL_AUDIT.md). The historical count was **9 PASS, 35 PARTIAL**. See the [current per-version findings](ITERATION_10_VERIFICATION.md#requirement-review) for R01–R44. R11–R18 passed preservation checks; factual use is assessed separately. R19–R24 are open questions. Both complete panels have unresolved substantive defects.

## Engineering

| ID | Status | Implementation or test evidence | Gap or next check |
|---|---|---|---|
| ENG-01 | PASS (offline) | `ChargeSheetInput`, `charge_sheet_schema.json`, input tests | Retain wrong shape and unknown-field tests |
| ENG-02 | PASS (offline) | `accept_charge_sheet`, invalid-input call counter | Retain reordered, altered and result-file cases |
| ENG-03 | PASS (offline) | Registry freshness and provenance tests, P1 | Verify original source during installation |
| ENG-04 | PARTIAL | P2, `prompts/common.md`, `src/validators.py` | Paraphrased hindsight and excluded-source coverage |
| ENG-05 | PARTIAL | P2, `Claim` and citation checks | Verify entailment and unstructured assertions |
| ENG-06 | PARTIAL | Five distinct required rows for Grey Worm and Mill; [counterfactual projection tests](../../tests/unit/test_reliability.py) | Check options introduced elsewhere and quality of tradeoffs |
| ENG-07 | PARTIAL | P2 and marker-only cases in `test_backend_validators_adversarial.py` | Assess actual admissions and assigned answers |
| ENG-08 | PASS (listed mechanical checks) | Validators, unit and adversarial negative cases | P2 remains outside these guarantees |
| ENG-09 | PARTIAL | Prior [calibration](EVALUATOR_CALIBRATION.md); Iteration 12 recovered one contradictory review and measured lower review cost for the completed pair | Missed unsupported claims; independent calibration pending |
| ENG-10 | PARTIAL | Live bounds respected; 16 scoped corrections in Iteration 12; reconstruction, repeat stop and tamper checks | Q44 lexical check may reject paraphrases; repaired prose still requires inspection |
| ENG-11 | PASS (offline) | Backend, UI, saved state and CLI checks; zero, two and three accepted judgments | Recheck live/provider failures only with authorization |
| ENG-12 | PASS (tested cases) | P4 regressions; both Iteration 08 partial bundles reopened with the two eligible judgments and visible failure | Verify hosted failure paths |
| ENG-13 | PASS (offline Windows) | E12/P6; `test_storage_integrity.py`, real reader locks, CLI and UI reopening | E13 unknown historical cause; no power-loss or remote filesystem guarantee |
| ENG-14 | PARTIAL | `test_config.py`, concurrent budget tests, mocked restricted-key and account preflights, and a queued dispatch check after generation 402 | Verify the updated inference-key path on the actual deployment |
| ENG-15 | PARTIAL | Iteration 12: 60 execution requests reconciled across three starts; both panels completed | Recheck provider availability and limits before any separately authorized future use |
| ENG-16 | PARTIAL | Draft 2020-12 and generator tests pass; audit E7 | QA subset checker misses constraints; align coverage claims |
| ENG-17 | PARTIAL | `.gitignore`, current tracked inventory, Iteration 02 file checks | Rights and release-history review still required |
| ENG-18 | PASS (offline scope) | [Iteration 03 verification](ITERATION_03_VERIFICATION.md), repeated suites and separate mock batches | No live or hosted assurance |
| ENG-19 | PASS (offline) | P8: 28 empty/swapped/truncated/edited checks across seven roles blocked before calls | Trust in privately distributed original remains necessary |
| ENG-20 | PASS (offline) | E9/P4; `test_result_integrity.py` exercises explicit inspection, navigation, rerenders and downloads | Session state ends with the Streamlit session |
| ENG-21 | PASS (offline) | E10/P5; strict import mutations, failed-judge citation, count and export checks, valid partial result | Files remain unauthenticated; substantive review separate |
| ENG-22 | PARTIAL | P7, [private setup](../architecture/ASSET_DISTRIBUTION.md); [mount tests](../../tests/unit/test_hosted.py), fresh Linux dependency install and startup in WSL, Windows local checks | Render environment, independent distribution and rights unverified |
| ENG-23 | PARTIAL | Separate app sessions, no shared run discovery, fixed checksummed historical filenames, instructor-only server confirmation, mocked balance and concurrency tests | Verify the released Render revision, rights, access, real shared-key permissions, capacity and retention; local mode remains single-user |

## C1–C5 follow-up

| Finding | Change in Iteration 02 | Remaining evidence |
|---|---|---|
| C1 | Observable conditions, failure paths and rubric | Independent review and implementation checks pending |
| C2 | Updated [operating context](../../AGENTS.md), private setup and safe environment | Verify future agent runs follow it |
| C3 | Four genuine local revisions confirmed in Iteration 02; six through the Iteration 03 plan | Submitted revision and access unverified |
| C4 | [Audit index](../audit/AUDIT_INDEX.md) separates retrospective and contemporary records | Earlier missing records remain unknown |
| C5 | Current handoff, architecture, course status and evidence reconciled | Keep historical reports dated; reassess after fixes |
