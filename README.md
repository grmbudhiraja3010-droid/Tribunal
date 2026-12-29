# Tribunal · TRB-JS-001

Tribunal helps a student assess whether Jon Snow’s decision was justified given what he could reasonably have known at the time. Four advocates argue from the same agreed record. Three judges apply different ethical frameworks. Their opinions stay separate; **you make the final assessment**.

## Application access

Use the existing Render URL and **Course access code** supplied privately by the owner. After the owner deploys the update and provisions the two snapshots, the app offers previous AI results and free demonstrations. Fresh execution requires a separate **Instructor access code**. The public source contains neither the private case nor the snapshots.

## Quick start

Enter the **Course access code**, click **Enter Tribunal**, and open **How to use** on **The case**. Start with a previous panel, then try a free demonstration.

**A. View previous AI results — no credits**
1. Under **View Previous AI Results**, click **View V1 Results — Single-model Tribunal**.
2. Open **Arguments**, **Judgments** and **Evaluation and audit**. Check the original date and version under **Displayed run**.
3. Use **View V1 Results** or **View V2 Results** on any results tab to compare without leaving it. **Return to Fresh Result** restores the latest completed or partial live panel in this session.

**B. Generate a fresh AI result — instructor only, paid**
1. On a results tab, **Start New Tribunal** returns to **The case**, the only place to configure runs. Choose the included charge sheet or submit the unchanged template and choose **Tribunal version**.
2. Under **How to run**, choose **Live execution**. Review the spending limit, enter **Instructor access code**, check **I authorize this paid run**, and click **Run Tribunal** once.
3. Wait for advocacy and judging, then download **Run Snapshot (.json)** under **Evaluation and audit**. Authorize each new run separately.

**C. Explore the offline demonstration — no credits**
1. On **The case**, choose the included charge sheet and select **Tribunal version**. Choose **Offline demonstration** if **How to run** is shown.
2. Click **Explore offline demonstration**. Follow **Arguments**, **Judgments** and **Evaluation and audit**. These are fixed examples labeled **Not evaluated — offline demonstration**.

## UI walkthrough

| Section | What to look for |
|---|---|
| **The case** | Read the decision, **Agreed evidence · F11–F18** and **Open questions and evidence rules**. Choose **Use the included charge sheet** or **Upload a charge sheet** → **Download charge sheet (.json)**, then upload it unchanged (up to 64 KB). Altered facts or different cases are rejected. The version selector stages the next run. |
| **Arguments** | Expand each name: Jon Snow and Tyrion Lannister for the defense; Daenerys Targaryen and Grey Worm for the prosecution. Read position, reasons, cited evidence, objections, replies, doubts and closings. Incomplete advocacy can block judging. |
| **Judgments** | Compare **Duty and Right** (Kant), **Harm and Liberty** (Mill), and **Power and Responsibility** (Arendt). Check the evidence, objection and reversal condition for each independent opinion. A withheld judge has no verdict. You make the final assessment. |
| **Evaluation and audit** | Check execution status, model assignments, structure and evidence checks, model review, referrals, repairs, elapsed time, tokens and charges when measured. Download **Full Dossier (.md)**, **Run Snapshot (.json)** or a separate **Independent Judge Rulings** report before leaving. |

The screenshots show the real interface with a fictional bridge case to protect the course record.

![The case: charge-sheet options, version selection and offline demonstration](docs/images/tribunal-start.png)

![Judgments: three separate ethical opinions about the fictional bridge closure](docs/images/tribunal-judgments.png)

**Displayed run** identifies the version, source, date and evaluation; changing the next-run settings does not change it. If live is unavailable, open **Live setup diagnostics** on **The case**. A missing panel or denied live start leaves the offline workflow available. To reopen an authorized download, use **Review previous results** → **Inspect Uploaded Result**. It is labeled **Unverified Result File**. See the [user guide](docs/USER_GUIDE.md#troubleshooting) for recovery.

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

To verify an existing local bundle without model calls, use `main.py --inspect-run DIRECTORY`. Keep original records private. See [Iteration 14 checks](docs/iterations/14-protected-live-execution.md#execution-and-verification).

## Deployment

The [Render runbook](docs/DEPLOYMENT.md) explains how to update the existing service, keep the previous panels mounted as private secret files, configure separate instructor access and verify the update. The Free plan loses temporary runs on restart and has cold starts.

## Engineering audit trail

[Root context](AGENTS.md) · [Specification](SPECIFICATION.md) · [Audit index and revisions](docs/audit/AUDIT_INDEX.md) · [Design decisions](docs/decisions/ARCHITECTURAL_DECISIONS.md) · [Requirements traceability](docs/verification/TRACEABILITY.md) · [D1–D6 and course sources](docs/COURSE_COMPLIANCE.md)

OpenCode continued earlier work by Codex and Antigravity. The audit identifies what was verified and which early records are retrospective.

## Known limitations

- The app handles one agreed case and requires authorized private assets. The Iteration 14 release and actual hosted paid execution still require owner verification.
- Genuine completed results contain unsupported forecasts, attribution errors and institutional assumptions. See the [findings](docs/verification/ITERATION_12_VERIFICATION.md#requirement-review) before drawing conclusions.
- Snapshot checksums verify configured file integrity. Uploaded files remain unauthenticated. Server-side provider limits protect the shared key; the app’s reservations and cooldown do not coordinate with other machines or persist across restarts. Downloads include course content and must stay private.
