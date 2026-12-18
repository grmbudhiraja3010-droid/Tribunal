# QA remediation verification — 2026-12-19

All execution used the existing project `.venv`, injected offline providers, and mock mode. No live model API request or Git operation was performed. The independent QA report supplied by Antigravity recorded the earlier baseline as 69 passed, 1 skipped, 9 subtests passed; that baseline is attributed to the report, not rerun before this iteration's edits.

| Check | Actual result |
|---|---|
| Full `.\.venv\Scripts\python.exe -m pytest -q` | **78 passed, 3 failed, 1 skipped, 20 subtests passed**. The three failures are existing independent tests that explicitly expect the defects corrected below. |
| `.\.venv\Scripts\python.exe -m pytest -q tests/unit/test_semantic_and_retry_regressions.py tests/unit/test_end_to_end_controls.py` | **18 passed, 11 subtests passed**. |
| `.\.venv\Scripts\python.exe main.py --mode mock` | Completed: `runs/20261218T184440Z-b906d07472/result.json` (UTC timestamp in run ID). |
| `.\.venv\Scripts\python.exe -m pip check` | No broken requirements found. |
| Fresh source export simulation | Without ignored case assets, exit code 1 with explicit missing-assets error. After authorized local assets were copied into the temporary export, offline mock execution exited 0. Existing `.venv` interpreter was used; this is not a fresh Git clone or dependency installation. |

The three failing protected tests are in `tests/adversarial/test_backend_validators_adversarial.py`: `test_backend_orchestrator_aborts_retry_immediately_on_exception` expects a single malformed-output attempt; `test_backend_validator_structural_bypass_gaps_documented` expects known hindsight/numeric bypasses; and `test_settings_mock_semantic_review_inconsistency` expects direct construction to accept an incompatible configuration. Their owner should replace those assertions with assertions of the requested corrected behavior, without removing the test coverage. They were not modified here.

Regression tests cover malformed role/evaluator output and repair exhaustion, targeted correction feedback, authentication and transport error classification, the shared request budget including concurrent/evaluator calls, malformed SDK responses, incompatible settings, counterfactual and Mill-alternative structure, and known hindsight/numeric patterns. Existing canary tests inspect the requests for all four advocates and three judges, including isolated evaluator inputs and repair contexts. Semantic-review fixture tests inject representative defects and simulated reviewer findings and verify that feedback triggers isolated repair. The fixture is a test oracle, not a live model or an empirical measure of evaluator accuracy.

Semantic review is optional; when disabled, `semantic_status` remains `not_run`, and valid citations or admission markers cannot establish factual support or substantive concession. Even when enabled, an LLM evaluator is fallible and must not be treated as proof of truth. Existing deterministic patterns cover selected examples only; paraphrases, unsupported claims, and omitted analyses can still escape. No controlled live call, model-compatibility test, deployment or publication was performed. The public distribution problem and required private case files are described in `docs/architecture/ASSET_DISTRIBUTION.md`.
