# Tribunal · TRB-JS-001

This course project helps a student examine a disputed decision. Four advocates make separate arguments from the same record. Three judges apply different ethical frameworks to all four arguments. The student compares their reasons and makes the final decision.

## For the course reviewer

Start with the [user guide](docs/USER_GUIDE.md), [Iteration 10 results](docs/verification/ITERATION_10_VERIFICATION.md) and [private deployment procedure](docs/DEPLOYMENT.md). This is a local release candidate. Academic approval and public release remain open.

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

Choose the bundled sheet or upload the unchanged template. Select **Tribunal version**, keep **Backend Mock (Offline)** selected, click **Run Tribunal**, then open **Arguments** and **Judgments**. **Evaluation and audit** shows model assignments and downloads. A selector change stages the next run. A new execution becomes active even if it fails. To inspect an older result, click **Load Selected Run** or **Inspect Uploaded Result**. Inspected files remain unverified. Stop Streamlit with `Ctrl+C`.

Check a local bundle without invoking agents using `.\.venv\Scripts\python.exe main.py --inspect-run "runs\<run_id>"`, substituting the actual directory. The app excludes incomplete or inconsistent folders. Keep them private for diagnosis. Use a disposable `RUNS_DIR` for `.\.venv\Scripts\python.exe -m pytest -q -rs --tb=short`.

## Configuration and release · 28 December 2026

For authorized live execution only, configure `OPENROUTER_API_KEY` privately. Version 1 uses `OPENROUTER_MODEL`. Version 2 uses the candidates in [routing.py](src/routing.py) or `OPENROUTER_V2_MODELS`, seven comma-separated explicit IDs in order: Jon, Tyrion, Daenerys, Grey Worm, Kant, Mill, Arendt. Confirm their current availability, distinct identities, structured output support and pricing before spending. Five OpenAI and two Google model IDs are proposed; the assignment is configurable. Use the same `OPENROUTER_EVALUATOR_MODEL` and review setting for both versions. The live UI defaults to review enabled; the CLI requires `--semantic-review`.

`MAX_COST_USD` defaults to **0.50 per execution**. This local estimate uses reservations and returned provider charges. Keep a provider-side key limit as the final spending control across multiple runs. See [budget and deployment controls](docs/architecture/OVERVIEW.md). Paid execution, release and publication require separate authorization.

## Verification

**[Iteration 10](docs/verification/ITERATION_10_VERIFICATION.md) · PARTIAL.** 399 passed, 1 skipped and 22 subtests passed. V2.1 and V1.2 completed on one freeze; V1.1 retained two advocates and blocked judges. Four-width browser checks passed locally. The [reviewer calibration](docs/verification/EVALUATOR_CALIBRATION.md) and separate findings document missed defects. Paid work is closed.

[Iteration 03](docs/verification/ITERATION_03_VERIFICATION.md): three consecutive suites each returned **167 passed, 0 failed, 1 skipped, 22 subtests passed**. The backend-absent check skipped because the backend was installed. Mock outputs are handwritten fixtures. Live model behavior and evaluator accuracy remain unverified.

**[Iteration 09 live verification](docs/verification/ITERATION_09_VERIFICATION.md) · PARTIAL.** Both versions completed with four advocates and three independent judgments on the same frozen build. Automated approvals missed unsupported claims. The final grounding and repair changes have offline coverage only. [Course status](docs/COURSE_COMPLIANCE.md) records remaining academic review, public access and deployment checks.
