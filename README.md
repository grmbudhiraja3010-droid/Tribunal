# Tribunal · TRB-JS-001

Tribunal helps a student assess whether Jon Snow’s decision was justified given what he could reasonably have known at the time. Four advocates argue from the same agreed record. Three judges apply different ethical frameworks. Their opinions stay separate; **you make the final assessment**.

## Application access

**Deployment pending.** No public app URL has been verified. For review, obtain the deployment link, course access code and authorized V1 and V2 **Run Snapshot (.json)** files privately from the owner. The Render configuration supports offline demonstration and historical inspection, with no paid model access. The source repository contains neither the private case pack nor the live snapshots.

## Quick start

1. Open the supplied app link and enter the course access code. On **The case**, read the decision and expand **Agreed evidence · F11–F18**.
2. To submit the agreed input yourself, select **Upload a charge sheet**, click **Download charge sheet (.json)** and upload that file unchanged. You can also use the included sheet. The app rejects an altered or different case.
3. Choose **V1** or **V2** under **Tribunal version**, then click **Explore offline demonstration**. This runs the workflow with fixed example outputs. It makes no model calls.
4. To inspect genuine previous AI work, expand **Review previous results**, upload the owner’s V1 **Run Snapshot (.json)** and click **Inspect Uploaded Result**. Review its arguments and judgments, then repeat with the V2 file. Uploading replaces the active view and makes no model calls. The app labels uploaded files **Unverified Result File** because it cannot authenticate who generated them.

## UI walkthrough

| Section | What to look for |
|---|---|
| **The case** | The agreed input, what each fact supports and what remains disputed. The displayed run identifies the version, state and source; the selector stages the next execution. |
| **Arguments** | Two defense and two prosecution submissions; expand the evidence and read the strongest challenge, reply and doubt. |
| **Judgments** | **Duty and Right**, **Harm and Liberty**, and **Power and Responsibility**. Compare their reasoning and what could reverse each ruling. A failed role has no verdict. |
| **Evaluation and audit** | Review status, attempts, model assignments and receipts when available. Download **Full Dossier (.md)**, **Run Snapshot (.json)** or a separate judge report. Save files before closing the session. |

The screenshots show the real interface with a fictional bridge case to protect the course record.

![The case: charge-sheet options, version selection and offline demonstration](docs/images/tribunal-start.png)

![Judgments: three separate ethical opinions about the fictional bridge closure](docs/images/tribunal-judgments.png)

See the [user guide](docs/USER_GUIDE.md) for error recovery and report details.

## V1 versus V2

- **V1:** `google/gemini-3.1-flash-lite` plays all seven independent roles in the verified executions.
- **V2:** [seven distinct participant models](src/routing.py) play those same roles.

Only participant routing changes. The case, profiles, workflow, formats, checks and limits are shared. Both measured panels used `google/gemini-3.5-flash` as a separate reviewer. The offline examples demonstrate the interface and workflow; they do not measure either model configuration.

## Agent workflow

```mermaid
flowchart TD
    input["User submits the agreed charge sheet"] --> check["Check the record and all seven role profiles"]
    check --> a["Four separate advocate requests<br/>Each: same case, own profile"]
    a --> gate{"All four submissions accepted?"}
    gate -->|No| stop["Show advocacy failure; no judges run"]
    gate -->|Yes| j["Three separate judge requests<br/>Each: same case, all four ordered arguments, own profile"]
    j --> out["Display each eligible ruling separately<br/>Failed judge: no verdict"]
    out --> user["User makes the final assessment"]
```

Advocates do not see each other’s submissions. Judges never see each other’s rulings. See [architecture](docs/architecture/OVERVIEW.md) and [design decisions](docs/decisions/ARCHITECTURAL_DECISIONS.md).

## Evidence safeguards

Only the approved F11–F18 record is active. Profile concessions do not introduce new facts. The workflow distinguishes observations from inferences, predictions and counterfactuals, excludes hindsight, and checks citations and assigned outputs. A citation proves neither relevance nor entailment. See the [specification](SPECIFICATION.md) and [input and result formats](contracts/API_CONTRACT.md).

## Evaluation and experimental results

The [44-item rubric](docs/verification/SEMANTIC_RUBRIC.md) distinguishes mechanical checks, optional model review and human assessment. **Unavailable** or **not run** review is no approval; positive review can miss material defects.

| Completed V1 + V2 pair | [Iteration 10](docs/verification/ITERATION_10_VERIFICATION.md#matched-local-verification) | [Iteration 12](docs/verification/ITERATION_12_VERIFICATION.md#live-comparison) | Change |
|---|---:|---:|---:|
| Provider cost | USD 0.395030155 | USD 0.315008555 | **20.3% lower** |
| Evaluator input tokens | 150,386 | 119,128 | **20.8% lower** |
| Combined elapsed time | 123.033 s | 103.936 s | **15.5% lower** |

Each iteration contributed one completed run per version. The table excludes incomplete runs and diagnostics. The six individual verdicts matched their earlier counterparts, but the reasons differed. The sample cannot establish causality, reliability, academic quality or general model superiority. Read the [independent opinions and repair outcomes](docs/verification/ITERATION_12_VERIFICATION.md#individual-results-and-repairs), [reasoning defects](docs/verification/ITERATION_12_VERIFICATION.md#requirement-review) and [evaluator calibration](docs/verification/EVALUATOR_CALIBRATION.md).

## Installation and configuration

Install Python 3.13.7 and obtain the [ten authorized private assets](docs/architecture/ASSET_DISTRIBUTION.md) under `assets/`. In PowerShell at the repository root, create `.venv` if absent with `py -3.13 -m venv .venv`. Then:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-render.txt
$env:PYTHON_DOTENV_DISABLED = '1'
$env:OPENROUTER_API_KEY = $null
$env:OPENAI_API_KEY = $null
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open `http://localhost:8501`. No key is needed. Use the [protected live procedure](docs/DEPLOYMENT.md#protected-instructor-live-access) only with separate processing and spending authorization.

## Testing and reproducibility

In the same offline shell:

```powershell
$env:RUNS_DIR = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q -rs --tb=short
.\.venv\Scripts\python.exe main.py --mode mock --version v1
.\.venv\Scripts\python.exe main.py --mode mock --version v2
```

To verify an existing local bundle without model calls, use `main.py --inspect-run DIRECTORY`. Keep the original records private. See [verification](docs/iterations/13-submission-readiness.md#execution-and-verification).

## Deployment

The [Render runbook](docs/DEPLOYMENT.md) covers build and start commands, private provisioning, health, browser verification and rollback. The Free plan loses local files on restart and has cold starts. The owner must confirm rights and instructor access before using it.

## Engineering audit trail

[Root context](AGENTS.md) · [Specification](SPECIFICATION.md) · [Audit index and revisions](docs/audit/AUDIT_INDEX.md) · [Design decisions](docs/decisions/ARCHITECTURAL_DECISIONS.md) · [Requirements traceability](docs/verification/TRACEABILITY.md) · [D1–D6 and course sources](docs/COURSE_COMPLIANCE.md)

OpenCode continued earlier work by Codex and Antigravity. The audit identifies what was verified and which early records are retrospective.

## Known limitations

- The app handles one agreed case and requires authorized private assets. Hosted access and instructor acceptance still need verification.
- Genuine completed results contain unsupported forecasts, attribution errors and institutional assumptions. See the [findings](docs/verification/ITERATION_12_VERIFICATION.md#requirement-review) before drawing conclusions.
- Hosted inspection does not generate new AI responses or authenticate uploaded files. Downloads include authorized case content and must stay private.
