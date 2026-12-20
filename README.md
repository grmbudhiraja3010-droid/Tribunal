# Tribunal · TRB-JS-001

This course project helps a student examine a disputed decision. Four advocates make separate arguments from the same record. Three judges apply different ethical frameworks to all four arguments. The student compares their reasons and makes the final decision.

## For the course reviewer

| Checkpoint · 22 December 2026, 12:00 | Final · 24 December 2026, 23:59 |
|---|---|
| [Specification](SPECIFICATION.md) · [Agent context](AGENTS.md) · [First commits and engineering record](docs/audit/AUDIT_INDEX.md) | [Six acceptance criteria](docs/COURSE_COMPLIANCE.md) · [Traceability](docs/verification/TRACEABILITY.md) · [44-item rubric](docs/verification/SEMANTIC_RUBRIC.md) |

The [Streamlit interface and Python workflow](docs/architecture/OVERVIEW.md) validate a single case, run isolated roles in two phases and store local audit files. Pydantic checks structure. A separate optional model review and human inspection address reasoning quality.

## Offline demonstration on Windows

A checkout alone cannot run the case. Obtain the **ten authorized private files** through the course owner and place them under `assets/`:

- `original_asset_pack.md`, `charge_sheet.md`, `agreed_facts.json`
- `advocates/`: `jon_snow.md`, `tyrion.md`, `daenerys.md`, `grey_worm.md`
- `judges/`: `kant.md`, `mill.md`, `arendt.md`

Follow the [private setup guidance](docs/architecture/ASSET_DISTRIBUTION.md). Keep these files, templates and runs private. The presentation is not needed at runtime.

Use the existing project `.venv` from the project root (tested with Python 3.13.7). If dependencies are missing, install only in that environment with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-ui.txt` when authorized. A fresh environment installation remains unverified.

In a disposable PowerShell session, disable credential loading before starting. The installed python-dotenv 1.2.2 supports the switch below; confirm support if using another version. No key is needed.

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
$env:OPENROUTER_API_KEY = $null
$env:OPENAI_API_KEY = $null
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS = 'false'
$env:RUNS_DIR = 'runs'
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe main.py --mode mock
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Choose the bundled sheet or upload the unchanged template. Keep **Backend Mock (Offline)** selected, click **Run Tribunal**, then open **4. Three Independent Judge Reports**. Inspect evidence and validation separately. A new execution becomes active even if it fails. To inspect an older result, click **Load Selected Run** or **Inspect Uploaded Result**. Inspected files remain unverified. Stop Streamlit with `Ctrl+C`.

Check a local bundle without invoking agents using `.\.venv\Scripts\python.exe main.py --inspect-run "runs\<run_id>"`, substituting the actual directory. The app excludes incomplete or inconsistent folders. Keep them private for diagnosis. Use a disposable `RUNS_DIR` for `.\.venv\Scripts\python.exe -m pytest -q -rs --tb=short`.

## Current evidence · 20 December 2026

[Iteration 03](docs/verification/ITERATION_03_VERIFICATION.md): three consecutive suites each returned **167 passed, 0 failed, 1 skipped, 22 subtests passed**. The backend-absent check skipped because the backend was installed. Mock outputs are handwritten fixtures. Live model behavior and evaluator accuracy remain unverified.

The [independent audit](docs/audit/OPENCODE_INITIAL_AUDIT.md) found unsupported reasoning and weak role-file checks that remain open. Iteration 03 addressed stale judgments, contradictory imports and Windows persistence in offline tests. The original intermittent trigger remains unknown. Shared local history needs session isolation before public hosting. Public repository access and deployment remain unverified. The course Definition of Done is incomplete.
