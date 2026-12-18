# Tribunal coding-agent context

Purpose: support the student's independent assessment of TRB-JS-001 using four independent advocates and three independent judges. Never produce an aggregate verdict or decide for the user. Read `SPECIFICATION.md`, `contracts/API_CONTRACT.md`, and the original asset pack before changing behavior.

Architecture: Python `asyncio` orchestration in `src/orchestrator.py`; Pydantic models and generated contracts in `src/schemas.py` and `src/contract_schemas.py`; evidence and case input in `src/evidence.py`; OpenRouter through the OpenAI-compatible SDK in `src/llm_client.py`; prompts in `prompts/`; Streamlit frontend in `app.py` and `ui/`. Runtime artifacts are private under `runs/`. The sole supported case is TRB-JS-001.

Ownership: backend agent maintains `src/`, prompts, contracts, backend assets, `tests/unit/`, `main.py`, backend requirements and engineering documentation. Antigravity owns `app.py`, `ui/`, `tests/integration/`, `tests/adversarial/`, and `docs/qa/`; do not modify them without explicit authorization. Preserve the original asset pack and professor's presentation unchanged. Do not publish or commit course materials or credentials without permission.

Environment: Windows PowerShell; use only `.\.venv\Scripts\python.exe` for Python and pip. Install with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-ui.txt`. Never install globally or send a live request unless explicitly authorized. `.env` is private; never print keys, include them in logs, or commit it. OpenRouter credentials may be sent only to the configured trusted OpenRouter HTTPS endpoint.

Isolation: every advocate gets the same accepted facts and only its own role profile; no advocate receives another submission. A judge starts only after all four validate, receives the same four submissions and no other judge's output. Repairs and semantic evaluation retain these boundaries. No consensus, voting, predetermined live verdict or fallback mock verdict is allowed.

Evidence: accept only TRB-JS-001 and original F11–F18 text; validate before provider calls. Separate agreed facts, predictions, inferences, counterfactuals, norms and profile concessions. Exclude hindsight, unsupported sources and modern criminal law. Citation existence and self-reported coverage are not proof of semantic support; use semantic and human review honestly.

Validation and failures: retain Pydantic models, generated JSON Schemas and runtime validation; update `contracts/` via `.\.venv\Scripts\python.exe -m src.contract_schemas`. Use at most two content repairs per role and configured API request, token, concurrency and timeout budgets. Keep successful judgments if one judge fails, mark overall execution incomplete, and never manufacture a verdict.

Verify with `.\.venv\Scripts\python.exe -m pytest -q`, `.\.venv\Scripts\python.exe main.py --mode mock`, and the applicable frontend result-loading checks. Add tests for behavioral changes. Report actual counts, skipped tests and failures; do not weaken tests. Update `SPECIFICATION.md`, `docs/verification/TRACEABILITY.md`, `docs/COURSE_COMPLIANCE.md`, and `docs/audit/` for each substantive iteration. Record intent, plan, evidence, actual results and unresolved limitations without inventing history.

Definition of Done: the six Session 4 Slide 8 criteria must be independently demonstrated, including user input, isolation, required output, three side-by-side judgments, visible failures, and an authorized deployment and public repository with audit trail. A local mock run does not prove live model quality, publication or deployment.
