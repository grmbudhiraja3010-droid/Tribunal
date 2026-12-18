# Iteration QA-02 — 2026-12-19

## Intent, specification and context

The user requested remediation of MAJ-001–003 in `docs/qa/QA_REPORT.md`, offline regression coverage, retry/budget/isolation checks, a clean-checkout assessment, and updates to audit and verification records. The user prohibited live API requests, Git operations, weakening tests and edits to frontend-owned files. Read `AGENTS.md`, `SPECIFICATION.md`, the API contract, case assets, QA report and relevant backend/test files. Context includes the professor's original requirement for independent judges and no default or combined verdict.

## Plan

Differentiate recoverable malformed output from transport, authentication and budget errors; use bounded repairs without contaminating other role contexts. Strengthen deterministic checks where reliable, specify substantive semantic-review criteria, test with injected fixtures, and fail closed when requested review cannot be completed. Verify local configuration and the shared budget, then assess what a clean export needs and document actual results and limitations.

## Execution and changes

- `src/errors.py`, `src/llm_client.py`, `src/orchestrator.py`, `src/evaluator.py`: typed malformed-output and budget errors, bounded role/evaluator JSON repairs, categorized authentication/transport/budget failures and targeted repair feedback.
- `src/config.py`: reject incompatible mock/semantic settings both through direct construction and environment loading; orchestrator also guards callers that bypass the settings class.
- `src/validators.py`, `src/contract_schemas.py`, generated judge schema and `prompts/evaluator.md`: selected hindsight and numeric patterns, Mill's mandatory alternatives, explicit counterfactual structure and an evaluator rubric for substantive admissions, paraphrased hindsight and factual support.
- `tests/unit/test_semantic_and_retry_regressions.py`: new offline regressions. `tests/unit/test_end_to_end_controls.py` retains its existing assertions but uses injected fake providers with synthetic live configuration because mock plus semantic review is now rejected.
- `src/evidence.py`, `docs/architecture/ASSET_DISTRIBUTION.md`: clear missing-private-assets error and publication-safe distribution proposal. `SPECIFICATION.md`, API contract, compliance, traceability and this verification record were updated.

## Verification and failures

Full suite: 78 passed, 3 failed, 1 skipped, 20 subtests passed. Focused new and isolation tests: 18 passed, 11 subtests passed. All three full-suite failures are protected independent QA tests asserting the previous bugs; they were not weakened or changed. Actual mock execution and the export simulation are recorded in `docs/verification/2026-12-19-qa-remediation.md`.

## Decisions and remaining limitations

The user explicitly prohibited live calls, Git operations and frontend edits, and those actions were not performed. Semantic checks cannot prove support or catch every paraphrase; injected fixture responses test orchestration, not the quality of a real evaluator. Semantic review remains optional and must be distinguished from deterministic validation and human review. The clean export cannot run without separately supplied private course assets. The independent QA owner needs to update the three obsolete assertions to expect corrected behavior. No publication, deployment, historical commit or approval is inferred.
