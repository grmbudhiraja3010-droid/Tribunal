# Tribunal software specification

Version 1, 18 December 2026. Audience: developers, reviewers, and the course evaluator. This specification describes the current TRB-JS-001 implementation and identifies UI work still required. Session 4 slides 3–8, 10–12 and 19–22 and the original asset pack are the sources; see `docs/COURSE_COMPLIANCE.md` and `docs/verification/TRACEABILITY.md` for evidence and open items.

## Problem, intent and users

The Tribunal helps a student examine whether Jon Snow's specified act was justified, using competing, evidence-grounded arguments and independent moral and political judgments. The primary user is the course student; a reviewer inspects evidence and audit records. The intent is to support the user's own decision, not supply an authoritative moral answer. The sole supported case is TRB-JS-001 as described in the original asset pack. Live model use, public publication, arbitrary new cases, unrestricted debate, modern criminal-law analysis and a combined verdict are outside the scope of an offline verification run.

## Professor-mandated requirements

| ID | Verifiable requirement |
|---|---|
| PROF-01 | Accept a user-submitted TRB-JS-001 charge sheet in the documented agreed input format. The app must provide a discoverable submission action and report validation errors. |
| PROF-02 | Run four advocates in separate contexts with the same accepted record; run three judges in separate contexts with all four validated arguments and no other judge's output. |
| PROF-03 | Each advocate output has one-sentence position, three cited points, strongest opposing point and response, one doubt, and a closing of at most 120 words. |
| PROF-04 | Each judge output has exactly one allowed verdict, a profile principle, at least two cited reasons, the strongest objection and response, and a doubt that could change the verdict. |
| PROF-05 | Present all three judgments side by side without voting, averaging, or a merged verdict. The user independently reaches any final decision. |
| PROF-06 | Show a failed execution or failed role as a failure; never use a default or fabricated verdict for failure. |
| PROF-07 | Deploy the app and make its repository and engineering audit trail public. No deployment or publication occurs without the user's authorization. |
| PROF-08 | Keep a specification, coding-agent context file, and initial repository commits for the checkpoint; retain an auditable record of decisions, actions and verification. |
| PROF-09 | Record the seven workflow stages: intent, specification, context, plan, execution, verification and audit trail. |
| PROF-10 | Specify the interface's user flow, information hierarchy, interaction model and slow, failed, and empty feedback states. |

## Additional engineering requirements

| ID | Verifiable requirement |
|---|---|
| ENG-01 | The input document has `document_type`, `case_id`, `charge_sheet`, and eight ordered `facts` with `evidence_id` and `original_text`; unknown fields are rejected. |
| ENG-02 | Only case TRB-JS-001 with the complete original charge sheet and original F11–F18 wording is accepted. Alteration, omission, wrong case and result-file input fail before any provider call. |
| ENG-03 | Each accepted input creates a fresh evidence registry containing its fact text and trusted original provenance, admissibility and temporal metadata. No profile or output becomes evidence by assertion. |
| ENG-04 | Only agreed facts are enabled by default. Novel-only material, interviews, fan theories, modern criminal law and post-decision events are excluded. Supplementary TV evidence is not admitted by this implementation. |
| ENG-05 | Classify audit claims as FACT, INFERENCE, PREDICTION, COUNTERFACTUAL, NORMATIVE or PROFILE_CONCESSION; cited IDs must exist, and factual, inferential, predictive and counterfactual claims require citations. |
| ENG-06 | Alternatives recorded in the audit include feasibility, time, control of forces, consequences of failure and evidence references. An explicit counterfactual claim and Judge Mill's Q36 assessment each require at least one structured alternative. Semantic review must assess whether alternatives discussed elsewhere have corresponding analysis. Predictions and counterfactuals are explicitly labeled in structured claims. |
| ENG-07 | Each advocate's audit includes the mandatory-admission coverage marker from its profile. Each judge includes nonempty answers to its assigned five questions and references all four advocates. Marker presence is not semantic proof. |
| ENG-08 | Reject schema errors, incorrect role IDs, unsupported evidence IDs, duplicated points, missing required judge question entries, excessive closing length, and known prohibited text patterns. |
| ENG-09 | A separate optional semantic evaluator assesses all visible assertions and citations, paraphrased hindsight, substantive admissions, alternatives and role fidelity without deciding whether a verdict is morally correct. An unreviewed submission is marked `not_run`; a failed or unavailable requested review does not validate the role. Mock mode and semantic review are incompatible. Human review remains necessary. |
| ENG-10 | A role receives at most one initial generation and two content repairs, including malformed JSON. The evaluator has its own bounded output repairs, all charged to the shared request budget. Authentication and exhausted transport/budget failures do not consume additional role-content repairs. An advocate failure blocks all judges; a judge failure retains other successful independent judgments. |
| ENG-11 | Run states are PENDING, RUNNING, COMPLETED, PARTIAL_FAILURE and FAILED; each role is PENDING, RUNNING, COMPLETED, FAILED or SKIPPED. Legacy lowercase status remains available to the existing frontend. |
| ENG-12 | Live failures never cause a mock response to be substituted. Offline mock results are labeled as fixtures and are not claims of live execution. |
| ENG-13 | Each run writes a unique local directory containing evidence snapshot, state manifest, role attempt outputs and validations, hashes, final result and separate successful judge reports. Files are private and ignored by Git. Checkpoints are records, not automatic resume. |
| ENG-14 | Provider credentials are read from environment configuration, are omitted from source and object representations, and are not intentionally written to prompts, reports or logs. Requests are limited by configurable concurrency, timeout, output tokens and total API attempts. |
| ENG-15 | OpenRouter uses the OpenAI-compatible SDK with configurable model IDs. Offline tests use injected providers; no live request is made during development verification. |
| ENG-16 | Pydantic models generate the standalone schemas; a standard JSON Schema validator checks the additional documented structural rules. Runtime and semantic checks are independently documented and tested. |
| ENG-17 | Preserve the original asset pack, course presentation, frontend-owned files, and independent QA tests; do not publish course materials or secrets. |
| ENG-18 | Run the full existing suite, new offline tests, an offline mock pipeline, and a frontend result-loading check. Record exact results, skipped tests and limitations. |

## Input, sequence and output

The JSON charge-sheet format is defined by `contracts/charge_sheet_schema.json`. The bundled case may be exported with `python main.py --write-charge-sheet-template PATH`; a file is accepted via `--charge-sheet PATH` or the `charge_sheet` argument of `run_tribunal`. The discriminator distinguishes this input from a stored `result.json`. Structural validation precedes exact comparison with the authoritative case, construction of the run registry, provider creation and all model calls. Only then does the pipeline generate four advocates concurrently, validate and repair them, wait for all four, and run three judges concurrently on an identical frozen case and ordered advocate set. Each role has a fresh context. Final result and lifecycle fields are specified in `contracts/API_CONTRACT.md`.

The schema is a machine-checkable shape and citation contract, not a proof that a citation supports a proposition. An ID may exist yet be irrelevant. An LLM semantic evaluator is a fallible second assessment, not independent human evidence or ground truth. Unverified profile concessions such as the unarmed claim and the Varys claim must not become established facts. Predictions, counterfactuals, possible motives and institutional-collapse assumptions must not be stated as certain facts. The complete original case rules and profiles remain controlling.

## Interaction specification

The user flow is: inspect the case, select or submit a charge sheet, receive validation feedback, initiate a mock or explicitly configured live run, see running or failed state, inspect each independent argument and three judgments side by side, then make a personal decision. The case and input action appear before execution; failure/partial status and three separate outcomes appear before detailed audits. Empty, pending and failed states must identify the next action and must never appear as a default verdict. The independent Session 4 QA report records frontend implementation and offline checks for charge-sheet input, side-by-side comparison and failure states; see `docs/qa/QA_REPORT.md`.

## Acceptance and Definition of Done

Acceptance requires independent evidence for every PROF requirement, passing verification for ENG requirements, a real frontend input flow and side-by-side reports, a deployed app and public repository with an audit trail when authorized. Offline fixture checks alone do not establish semantic accuracy, production readiness, successful live requests, publication, or deployment. Every iteration updates the traceability and audit records with actual results and unresolved failures.
