# Iteration S4-01: course requirements, 2026-12-18

This entry was written during the Session 4 implementation. It records what was actually observed, not inferred historical events.

## Intent and specification

The user requested the professor's seven-stage agentic workflow, a Slide 8 audit, a precise specification and coding-agent context, an engineering audit trail and ADRs, charge-sheet input, explicit failures and states, schema alignment, offline verification, and local Git readiness. References: `SPECIFICATION.md` PROF-01–10 and ENG-01–18; `docs/COURSE_COMPLIANCE.md`; `contracts/API_CONTRACT.md`.

## Context and prompt summary

Read the original asset pack again and all 25 slides plus notes from `Data/Initial_files/Session 4_ the Tribunal, agentic workflow, design and documentation.pptx`. The requested `assets/session4.pptx` path did not exist. The existing implementation, frontend ownership, QA report, unit/integration/adversarial tests, `.gitignore` and Git state were inspected. The user required preserving functional modules, not modifying frontend-owned files, not publishing course materials, and making no live API calls. The user explicitly authorized local Git initialization and local commits if identity was configured.

## Plan

Present the gap analysis; write specification and context; implement validated input and state tracking; align generated schemas and add tests; write the audit, ADRs and traceability; run all offline checks; initialize and inspect Git; commit only if allowed by the environment.

## Execution and files

- `src/evidence.py`, `src/schemas.py`, `src/orchestrator.py`, `src/contract_schemas.py`, `src/validators.py`, `main.py`: structured input, exact record checks, registry construction, run/role states, generated schemas and counterfactual validation.
- `contracts/`: input schema, regenerated role/validation schemas, state-bearing example and API documentation.
- `tests/unit/test_charge_sheet_and_states.py`: input, lifecycle, failure and schema checks.
- `SPECIFICATION.md`, `AGENTS.md`, `docs/COURSE_COMPLIANCE.md`, `docs/architecture/`, `docs/decisions/`, `docs/audit/`, `docs/verification/`: course specification, context, decisions, audit and traceability.
- `.gitignore`: excludes local secrets, environments, runtime artifacts, original assets and course-material directory. Frontend and independent QA files were not modified during this iteration.

## Verification and corrections

Baseline: 56 passed, 1 skipped, 4 subtests passed. Final: 66 passed, 1 skipped, 9 subtests passed; see the dated verification record for commands and mock run. An initial difficulty locating the requested presentation was corrected by using the matching deck already under `Data/Initial_files/`. The backend uses the existing frontend's legacy `status` alongside the new `execution_state` so old readers continue to work.

`git init` succeeded. User identity was configured. `git add` failed because the environment denied creation of `.git/index.lock`; no commit was made. Ignore checks show the existing credential file, course asset locations, virtual environment and generated runs excluded. No history was invented, no files discarded and nothing pushed.

## Remaining limitations and human decisions

The human requested no live requests, publication or frontend edits. The backend supports the one agreed case only. The frontend still needs charge-sheet submission, explicit lifecycle/failure handling and side-by-side judgments. Publication and deployment are not done. No live model or semantic evaluator was exercised; evidence entailment and substantive admissions need human review. Existing independent tests deliberately document some deterministic bypasses and were not changed. The schema generator adds structural restrictions, while runtime-only and semantic checks remain distinct. Local file checkpoints do not provide automatic resume or hosted durability.
