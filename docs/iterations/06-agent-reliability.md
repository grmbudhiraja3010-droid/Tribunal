# Iteration 06 — Functional Tribunal and dual-version implementation

## Intent
Complete the core graded requirements within the remaining
time and OpenRouter budget.

## Requirement sources
- Sessions 1-9 slides and speaker notes.
- Original Tribunal asset pack and applicable updated requirements.
- Professor's latest two-version instructions.
- Existing specification and evaluation findings.

## Authorized scope
- Backend, frontend, prompts and configuration.
- Model routing, validation and orchestration.
- Unit, integration and regression tests.
- Engineering documentation and audit trail.
- Deployment preparation and security improvements.

## Implementation
- Resolve Iteration 05 advocate failures.
- Improve reasoning, admissions and repair reliability.
- Align structural and semantic evaluation.
- Implement single-model and seven-model versions.
- Add version selection and execution metadata.
- Strengthen profile and result integrity.
- Implement usage monitoring and expenditure controls.
- Verify both versions offline.
- Maintain specification and context documentation.

## Constraints
- Original total API budget: USD 5.
- Minimize additional expenditure.
- No paid execution without separate authorization.
- Preserve original assets and historical evidence.
- Never weaken existing tests.
- Preserve independent judgments.
- No publication or deployment without authorization.

## Deadline
29 December 2026, 23:55.

## Verification

**28 December 2026 · offline checks passed; live evaluation and release open.** Owner's pre-run commit `6f8434fd0d22fce95d25ea9404af70340193955d` included the [Iteration 05 outcome](05-live-tribunal.md) and this plan. At start `main` was one commit ahead of its tracking branch; only `Slides/` was untracked. Implementation is subsequent working-tree work. No Git writes, publication or deployment by OpenCode.

### Source and acceptance decisions

The owner confirmed the asset update is the two-version instruction. Original case materials were preserved. Reviewed relevant slide content and available notes locally. References below identify the private teaching material without distributing it.

| Source | Implementation or check |
|---|---|
| Sessions 1:12, 2:11, 3:11,26 | Human retains the decision. Keep responsibilities in [context](../../AGENTS.md). Python checks counts, identities and cost; people still evaluate substantive quality. |
| Session 4:3,7–8,13,16 | [D1–D6](../COURSE_COMPLIANCE.md), isolated sequencing, separate verdicts, explicit failures and visible active version. |
| Sessions 5:9,13,19 and 6:9,14,19–21 | [PROF-11](../../SPECIFICATION.md), configurable assignments, role-specific information and owner-prepared commit. |
| Sessions 7:5,14,16 and 8:44 | Inspect actual requests and failures separately from reasoning quality. [Review examples](../verification/EVALUATOR_CALIBRATION.md) explain why a prediction cannot establish a fact. |
| Session 9:14,16,19–22,25 | Isolate hosted sessions, keep credentials and slides private, preserve untrusted-input boundaries, update deadline. |

### What changed and why

- **PROF-02/11, ENG-14/15:** [routing](../../src/routing.py) and [OpenRouter client](../../src/llm_client.py) share one workflow. V1 assigns one model and V2 seven distinct IDs. Evaluator choice is independent. Override the candidate panel with `OPENROUTER_V2_MODELS`. Reconcile price-filtered estimates against returned usage; no automatic fallback. [Configuration and limits](../architecture/OVERVIEW.md).
- **ENG-07/08/09/19:** the first live trial exposed brittle copying, missing concessions, unlabelled interpretation and incomplete alternatives. [Generation](../../src/prompt_builder.py) now assigns each clause a short ID. The advocate must point to a visible field for each one. [Validation](../../src/validators.py) supplies the canonical marker without changing prose. [Storage](../../src/storage.py) checks the original response against the published representation. A false pointer remains a semantic defect. Reviews and repairs use the assigned profile; ambiguous reviews block automatic continuation. An unreviewed repair now records `not_run`.
- **ENG-20/21/23:** [Streamlit](../../app.py) stages the next version separately from the active run. Routing appears on screen and in exports. Hosted mode restricts entry, disables shared browsing, separates session roots and hides paid actions by default. The existing local workflow remains available.

### Reproducible checks

Windows, project `.venv`, disposable `RUNS_DIR` and pytest base directories, dotenv disabled, provider credentials removed and telemetry off during offline tests. See [offline setup](../../README.md). Used `python -B -m pytest -q -rs --tb=short --show-capture=no -p no:cacheprovider --basetemp <fresh-directory>`.

| Check | Observation |
|---|---|
| Dependency and baseline regression | `pip check`: no broken requirements. Existing suite after first implementation: 167 passed, one conditional skip, 22 passing subtests. |
| [New backend tests](../../tests/unit/test_dual_version.py) | First run: 20 passed, 1 failed. A duplicate configuration check still required the V1 model for V2. Removed the duplicate. Empty, swapped, shortened and edited extracts for all seven roles each blocked before generation. |
| SDK boundary | Intercepted HTTP transport for the real SDK. Each version used 16 synthetic requests including a rejection, repair and second review. All serialized request bodies matched across versions after removing only `model`. Tested cost reservations, unexpected identities, retained raw maps, saved bundles and semantic status. |
| [New UI tests](../../tests/integration/test_dual_version_ui.py) | Combined focused run: 24 passed. Switched versions in one app, checked old result until execution, three columns, reports and renewed confirmation. Two hosted-mode sessions used separate roots and skipped disk discovery. |
| CLI | Both `--mode mock --version v1` and `v2` completed and reopened via `--inspect-run`. |
| Full suite | **191 passed, 0 failed, 1 skipped, 22 subtests passed** in 28.92 s. The backend-absent fallback skipped because the backend was installed. |
| Documentation and scope | 194 local link targets across 32 Markdown files resolved; table widths consistent. All 34 specification IDs matched traceability; 44 rubric IDs present. Git whitespace check passed. A limited pattern scan found no key-like values in the 34 changed files and no private paths among changes. This does not certify release history. |

**Open evidence:** No paid generation or reviewer request. The owner-requested read-only key check was separate from these tests. Real model compatibility, actual cost of the revised workflow, human calibration, both live panels, private setup on a clean host, rights review, public repository access and deployment remain unverified. Fixture approvals cannot establish factual quality. See [traceability](../verification/TRACEABILITY.md) and [audit index](../audit/AUDIT_INDEX.md).
