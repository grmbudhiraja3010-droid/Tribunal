# Private course deployment runbook

**Prepared only.** Deployment, publication and further spending require owner authorization. The target is one Python 3.13 application with a version selector on one persistent server. Use a separate public source repository review and a protected application URL. Verify that restricted professor access meets the course's availability requirement before release.

## Preflight and private provisioning

1. Review the precise release commit, history, licenses, derived examples, tests and exports for rights and secrets. Obtain permission for case display, downloads and any external processing. Exclude private directories, recordings, presentations, keys, logs, raw bundles and private conversions. A public source tree alone cannot supply the course materials.
2. Use a non-administrator service account and a private working directory. Place the reviewed source there. Mount only the [ten authorized files](architecture/ASSET_DISTRIBUTION.md) read-only under `assets/`. Obtain a trusted SHA-256 manifest separately from the owner. Keep the server environment and private storage outside the web root. Never copy a development `.env`, `Data/` or `runs/` to the host.
3. From the source root on the approved Windows host, with a provisioned `.venv` and `TRIBUNAL_ASSET_MANIFEST` set to the private JSON manifest path:

```powershell
$ErrorActionPreference = 'Stop'
$env:PYTHON_DOTENV_DISABLED = '1'
$env:OPENROUTER_API_KEY = $null
$env:OPENAI_API_KEY = $null
$env:TRIBUNAL_HOSTED = '0'
$env:RUNS_DIR = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-ui.txt
if ($LASTEXITCODE) { throw 'Installation failed' }
.\.venv\Scripts\python.exe -m pip check
if ($LASTEXITCODE) { throw 'Dependency check failed' }
.\.venv\Scripts\python.exe -B -c "import os, json, hashlib; from pathlib import Path; from src.evidence import ROLES, ADVOCATES, profile, accept_charge_sheet; m=json.loads(Path(os.environ['TRIBUNAL_ASSET_MANIFEST']).read_text(encoding='utf8')); names=['charge_sheet.md','original_asset_pack.md','agreed_facts.json']+[('advocates/' if r in ADVOCATES else 'judges/')+r+'.md' for r in ROLES]; actual={n:hashlib.sha256((Path('assets')/n).read_bytes()).hexdigest() for n in names}; actual==m or exit(1); accept_charge_sheet(); list(map(profile,ROLES))"
if ($LASTEXITCODE) { throw 'Private asset verification failed' }
.\.venv\Scripts\python.exe -m pytest -q -rs --tb=short
if ($LASTEXITCODE) { throw 'Regression failure' }
foreach ($v in 'v1','v2') {
  .\.venv\Scripts\python.exe main.py --mode mock --version $v
  if ($LASTEXITCODE) { throw 'Mock failure' }
}
```

Keep test output private. Dispose of that shell. Use an approved secret store to inject a random high-entropy `TRIBUNAL_ACCESS_CODE` and an absolute `RUNS_DIR` restricted to the service account into the service process. Verify the account can write there and cannot serve files directly. Run from the source root:

```powershell
$env:TRIBUNAL_HOSTED = '1'
$env:TRIBUNAL_ALLOW_LIVE = '0'
$env:PYTHON_DOTENV_DISABLED = '1'
$env:OPENROUTER_API_KEY = $null
$env:OPENAI_API_KEY = $null
if (!$env:TRIBUNAL_ACCESS_CODE -or !$env:RUNS_DIR) { throw 'Missing private configuration' }
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --server.fileWatcherType none
```

4. Configure the service manager to run the above command under that identity. Keep port 8501 firewalled. Put an authenticated TLS reverse proxy in front of **every** path, including uploads and WebSockets. Allowlist the professor's institutional identity, require MFA, forward Host/Origin and WebSocket upgrade, disable caching and body logging, cap requests and connections per identity and limit upload bodies (allow multipart overhead). Preserve CORS and XSRF. Use one worker; no replicated or ephemeral permit storage. Verify `http://127.0.0.1:8501/_stcore/health` locally, then test the protected URL from a separate device.
5. Give the professor the URL and course code via separate authorized channels. Demonstrate both modes honestly: free fixture workflow, then explicit inspection of authorized historical files. A live demonstration requires the additional controls below. Repeat D1–D6 including wrong input, partial failure, desktop/mobile layout, independent downloads, refresh and isolation between two identities. Verify anonymous denial and public source access separately. Record URLs, revision, UTC time, browser, results and limitations. No such remote verification has occurred.

## Paid access stays off by default

Never expose an owner-funded key to public sessions. If separately authorized, restrict the proxy to the designated instructor for that window. Use a dedicated provider key with a hard remaining limit at or below the lesser of the approved shared allowance and a single run cap. If the provider cannot enforce it, keep paid access off. Set `MAX_COST_USD` no higher than that limit and at most 0.50. Use `MAX_CONCURRENCY=3`, `MAX_API_ATTEMPTS=50`, `MAX_OUTPUT_TOKENS=4000`, `MAX_REPAIRS=2`, `REQUEST_TIMEOUT_SECONDS=90`, the approved [panel](../src/routing.py), `OPENROUTER_MODEL=google/gemini-3.1-flash-lite`, `OPENROUTER_EVALUATOR_MODEL=google/gemini-3.5-flash` and the default trusted endpoint. Inject `OPENROUTER_API_KEY` only into this protected service.

Set `TRIBUNAL_LIVE_CODE` to a separate random instructor secret of at least 20 characters. Set `TRIBUNAL_LIVE_PERMIT` to an absolute path for a dedicated empty disposable file in a private persistent directory. **The app deletes this file before starting.** Never point it at another file. Issue exactly one permit after checking provider balance and the shared ledger, then set `TRIBUNAL_ALLOW_LIVE=1` and restart with the paid configuration. One in-process paid slot and atomic file removal prevent simultaneous authorized starts. No automatic reissue on restart, failure or timeout. Revoke access and rotate secrets after use. Reconcile all charges against the provider before considering a new authorization. The local estimate cannot guarantee the final bill.

## Operations and rollback

Hosted mode disables disk discovery, uses random session directories and sends downloads inline. There is no built-in user directory, distributed queue, rate limiter or automatic deletion. Set storage quotas, protect backups and agree retention before activation. Delete expired private session data under that policy after preserving required audit evidence. Check provider retention separately. On failure block proxy traffic, remove unused permits, disable paid mode, revoke the key, reconcile outstanding receipts and restore the last reviewed source and matching assets. Preserve failed bundles privately. Never regenerate to repair storage.
