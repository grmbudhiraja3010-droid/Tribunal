# Tribunal · TRB-JS-001

This course project helps a student examine a disputed decision. Four advocates make separate arguments from the same record. Three judges apply different ethical frameworks to all four arguments. The student compares their reasons and makes the final decision.

## How to use the Tribunal

1. **First visit:** Open **The case**, read the question and expand **How to use** and **Agreed evidence · F11–F18**.
2. **Charge sheet:** Start with **Use the included charge sheet**. To submit it yourself, choose **Upload a charge sheet**, click **Download charge sheet (.json)** and upload that file unchanged.
3. **Version:** Choose **V1 · One shared model** or **V2 · Seven distinct models** under **Tribunal version**. Both use the same case, roles and rules.
4. **Free demonstration:** Click **Explore offline demonstration**. It shows the complete workflow using fixed examples and makes no model calls.
5. **Live run:** If authorized, choose **Live execution** under **How to run**, review the cost notice, check **I authorize this paid run**, and click **Run Tribunal**. The hosted demonstration can have live mode disabled.
6. **Arguments:** Open **Arguments** to read Defense and Prosecution. Expand each evidence reference to see what supports the argument.
7. **Judgments:** Compare **Duty and Right**, **Harm and Liberty**, and **Power and Responsibility**. Each judge gives a separate opinion. The final assessment is yours.
8. **Evaluation and downloads:** Open **Evaluation and audit** to see which submissions are available and how they were reviewed. A model review can miss errors. Download **Full Dossier (.md)**, **Run Snapshot (.json)** or an individual report.
9. **Failure or previous result:** Keep any available reports and read the failure message before trying again. Under **Review previous results**, use **Load Selected Run** for a saved local bundle or upload a result and click **Inspect Uploaded Result**. Previous files are marked unverified and opening one makes no model calls.

*The screenshots use a fictional bridge example to show the interface without reproducing the private course case.*

![The case: charge-sheet options, version selection and the offline demonstration button](docs/images/tribunal-start.png)

![Judgments: three separate ethical opinions about the fictional bridge closure](docs/images/tribunal-judgments.png)

**What changed between V1 and V2?** In the [matched Iteration 10 runs](docs/verification/ITERATION_10_VERIFICATION.md#requirement-review), V1.2 met 3 of 44 engineering review items and V2.1 met 12. V1's first attempt stopped before judging when the reviewer returned contradictory responses. V1.2 and V2.1 both completed, but both contained unsupported reasoning. The Mill-inspired opinions differed; the other two pairs reached the same verdict. This is one completed panel per version, without independent academic grading. It does not establish that V2 generally improves quality or that different models will disagree.

## For the course reviewer

Start with the [user guide](docs/USER_GUIDE.md), [final comparison and R01–R44](docs/verification/ITERATION_12_VERIFICATION.md), [architecture decisions](docs/decisions/ARCHITECTURAL_DECISIONS.md) and [Render instructions](docs/DEPLOYMENT.md). This is a local release candidate. Academic approval and deployed access remain open.

| Checkpoint · 22 December 2026, 12:00 | Final · 29 December 2026, 23:55 |
|---|---|
| [Specification](SPECIFICATION.md) · [Agent context](AGENTS.md) · [First commits and engineering record](docs/audit/AUDIT_INDEX.md) | [Six acceptance criteria](docs/COURSE_COMPLIANCE.md) · [Traceability](docs/verification/TRACEABILITY.md) · [44-item rubric](docs/verification/SEMANTIC_RUBRIC.md) |

The [Streamlit interface and Python workflow](docs/architecture/OVERVIEW.md) support **Version 1** (one LLM for all participants) and **Version 2** (seven distinct LLMs). Only model assignment changes. Both use the same case, roles, validation, repair, judge barrier and comparison screen. The optional reviewer is separate from the seven participants. See [Iteration 06 and verification](docs/iterations/06-agent-reliability.md).

## Offline demonstration on Windows

A checkout alone cannot run the case. Obtain the **ten authorized private files** through the course owner and place them under `assets/`:

- `original_asset_pack.md`, `charge_sheet.md`, `agreed_facts.json`
- `advocates/`: `jon_snow.md`, `tyrion.md`, `daenerys.md`, `grey_worm.md`
- `judges/`: `kant.md`, `mill.md`, `arendt.md`

Follow the [private setup guidance](docs/architecture/ASSET_DISTRIBUTION.md). Keep these files, templates and runs private. The presentation is not needed at runtime.

Use the existing project `.venv` from the project root (tested with Python 3.13.7). If dependencies are missing, install only in that environment with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-ui.txt` when authorized. A separate wheel installation and isolated source export passed locally on Python 3.13.

In a disposable PowerShell session, disable credential loading before starting. The installed python-dotenv 1.2.2 supports the switch below; confirm support if using another version. No key is needed.

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
$env:OPENROUTER_API_KEY = $null
$env:OPENAI_API_KEY = $null
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS = 'false'
$env:RUNS_DIR = 'runs'
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe main.py --mode mock --version v1
.\.venv\Scripts\python.exe main.py --mode mock --version v2
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open `http://localhost:8501` and follow [How to use the Tribunal](#how-to-use-the-tribunal). A new run replaces the active result even if it fails. Stop Streamlit with `Ctrl+C`.

Check a local bundle without invoking agents using `.\.venv\Scripts\python.exe main.py --inspect-run "runs\<run_id>"`, substituting the actual directory. The app excludes incomplete or inconsistent folders. Keep them private for diagnosis. Use a disposable `RUNS_DIR` for `.\.venv\Scripts\python.exe -m pytest -q -rs --tb=short`.

## Configuration and release · 29 December 2026

For a protected Render Free demonstration use `requirements-render.txt` and `python -m src.hosted` with the [private file and access settings](docs/DEPLOYMENT.md). This launcher disables paid execution. Do not publish the course pack, provider credentials or results.

For authorized live execution only, configure `OPENROUTER_API_KEY` privately. Version 1 uses `OPENROUTER_MODEL`. Version 2 uses the candidates in [routing.py](src/routing.py) or `OPENROUTER_V2_MODELS`, seven comma-separated explicit IDs in order: Jon, Tyrion, Daenerys, Grey Worm, Kant, Mill, Arendt. Confirm their current availability, distinct identities, structured output support and pricing before spending. Five OpenAI and two Google model IDs are proposed; the assignment is configurable. Use the same `OPENROUTER_EVALUATOR_MODEL` and review setting for both versions. The live UI defaults to review enabled; the CLI requires `--semantic-review`.

`MAX_COST_USD` defaults to **0.50 per execution**. This local estimate uses reservations and returned provider charges. Keep a provider-side key limit as the final spending control across multiple runs. See [budget and deployment controls](docs/architecture/OVERVIEW.md). Paid execution, release and publication require separate authorization.

## Verification

**[Iteration 12](docs/verification/ITERATION_12_VERIFICATION.md) · PARTIAL.** 411 passed, 1 skipped and 22 subtests passed. V1.1 retained two judges; V2.1 and V1.2 completed with individual verdicts unchanged from Iteration 10. Completed-pair cost fell from USD 0.395030155 to 0.315008555. Unsupported predictions, authority assumptions and attribution errors remain. Human academic assessment and remote deployment checks are pending.

**[Iteration 10](docs/verification/ITERATION_10_VERIFICATION.md) · PARTIAL.** 399 passed, 1 skipped and 22 subtests passed. V2.1 and V1.2 completed on one freeze; V1.1 retained two advocates and blocked judges. Four-width browser checks passed locally. The [reviewer calibration](docs/verification/EVALUATOR_CALIBRATION.md) and separate findings document missed defects. Paid work is closed.

[Iteration 03](docs/verification/ITERATION_03_VERIFICATION.md): three consecutive suites each returned **167 passed, 0 failed, 1 skipped, 22 subtests passed**. The backend-absent check skipped because the backend was installed. Mock outputs are handwritten fixtures. Live model behavior and evaluator accuracy remain unverified.

**[Iteration 09 live verification](docs/verification/ITERATION_09_VERIFICATION.md) · PARTIAL.** Both versions completed with four advocates and three independent judgments on the same frozen build. Automated approvals missed unsupported claims. The final grounding and repair changes have offline coverage only. [Course status](docs/COURSE_COMPLIANCE.md) records remaining academic review, public access and deployment checks.
