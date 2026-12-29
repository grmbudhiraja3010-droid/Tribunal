# Deploy one protected Tribunal demonstration

**29 December 2026 · Render Free Web Service, native Python, one instance.** The public URL opens a course-code gate. Authorized users can submit the original input, run V1 or V2 with fixed outputs, inspect previously generated results and download reports. New paid execution is disabled on this service. No deployment has been made.

## Before opening Render

1. Confirm permission for third-party storage (including Render's region, dashboard users and retention), display, downloads and any past results shown. Confirm the instructor accepts a code-gated demonstration. Review the public source, history, examples, test fixtures and licenses. If permission is absent, **do not upload**. Demonstrate locally using the [README](../README.md) within the allowed audience; D6 stays open.
2. Review, commit and push the approved source changes yourself. Verify the exact revision on GitHub, including `src/hosted.py` and `requirements-render.txt`. Keep secrets, `Data/`, slides, `assets/`, results and private conversions out of Git. Disable automatic deploys and previews so future pushes or pull requests cannot run against the secrets.
3. On the trusted computer, verify the [ten original files](architecture/ASSET_DISTRIBUTION.md) against the owner's trusted inventory. Iteration 12 prepared `runs/tribunal-assets.json` locally. In PowerShell at the repository root get its checksum:

   ```powershell
   (Get-FileHash .\runs\tribunal-assets.json -Algorithm SHA256).Hash.ToLowerInvariant()
   ```

   On a fresh checkout with authorized inputs, create the bundle first:

   ```powershell
   .\.venv\Scripts\python.exe -B -m src.hosted pack
   ```

   Save the printed **SHA-256** for step 6. The command checks the case and profiles and writes only the ten named files as a single private `runs/tribunal-assets.json` (62,414 bytes from 46,619 here). It refuses to overwrite an existing file. For a replacement, move the old bundle to approved private storage first. Base64 preserves bytes across copy/paste; anyone with the file can decode it. Keep it out of tickets, logs and Git. A checksum detects copying errors; it cannot establish rights or source authenticity.

## Dashboard steps

4. Sign in to [Render](https://dashboard.render.com/). Choose **New → Web Service**. Connect GitHub and select the reviewed repository, or choose **Public Git Repository** and paste its HTTPS URL. Select the reviewed branch (normally `main`), a unique service name and an approved region. Leave **Root Directory** blank. Select **Python 3** and **Free**. Check the workspace's included usage and billing settings before proceeding. No disk or additional service is needed.
5. Enter these settings. Under **Advanced**, turn **Auto-Deploy** off, disable previews and set the health path. Keep one instance.

   | Setting | Value |
   |---|---|
   | Build Command | `python -m pip install -r requirements-render.txt && python -m pip check` |
   | Start Command | `python -m src.hosted` |
   | Health Check Path | `/_stcore/health` |

6. Add **Environment Variables** individually. Do not import `.env`.

   | Key | Value |
   |---|---|
   | `PYTHON_VERSION` | `3.13.7` |
   | `TRIBUNAL_HOSTED` | `1` |
   | `TRIBUNAL_ALLOW_LIVE` | `0` |
   | `PYTHON_DOTENV_DISABLED` | `1` |
   | `TRIBUNAL_ACCESS_CODE` | Generate a unique random 32+ character password in a password manager; share privately with authorized viewers only. |
   | `TRIBUNAL_ASSET_SHA256` | The 64 lowercase hex characters from step 3 |

   Leave `PORT`, `RUNS_DIR` and `TRIBUNAL_SECRET_DIR` unset. Omit all provider keys, live codes and permits. The launcher rejects paid settings and uses a fresh private temporary runs directory. Ordinary local startup remains on loopback.
7. Under **Secret Files → Add file**, set **File name** to exactly `tribunal-assets.json` (no directory). Open the private file locally in a plain text editor. Paste the entire single line into **Contents**, then **Done**. Clear clipboard history securely. If this panel only appears after creation, the first start will stop safely; open **Environment → Secret Files** and **Save and deploy**. Otherwise choose **Deploy Web Service** after configuring everything. Use the URL Render assigns.
8. Check **Events** and logs for the intended commit, successful build and healthy service. A configuration error calls for checking the code length, port and absence of live settings. A secret-file error calls for checking filename, complete contents, digest and clean checkout. A case error calls for rechecking the authorized originals. Never print secrets for troubleshooting. If memory or quotas prevent operation, stop and use the authorized local workflow.

## Acceptance and rollback

9. On another device open the HTTPS URL with `/_stcore/health` appended; expect `ok`. Then open the root in two separate browser profiles. Confirm a missing or wrong code reveals no case, history or execution button. Send the instructor the URL and code separately. Verify WebSocket operation by interacting with the app. A green health check alone cannot demonstrate this.
10. In A, download and re-upload the unchanged template, check an altered file is rejected, then run **Explore offline demonstration** with V1. In B, confirm there is no A result or disk listing and run V2. Verify four arguments, three independent judgments, visible fixture and unevaluated labels, no paid button, distinct run IDs and separate downloads. Refresh and check isolation again. Repeat on mobile. Authorized downloads contain course content and require private handling.
11. Give the instructor the authorized **Run Snapshot (.json)** files for both completed versions via a private channel. In **Review previous results**, upload one file and click **Inspect Uploaded Result**; repeat with the other. Check the unverified label, correct version, four arguments, three rulings and downloads in both. Also inspect the partial or failed snapshot and confirm missing verdicts stay missing. Opening a snapshot makes no model calls; a raw bundle is not needed. The upload sends the snapshot to Render during the session; share and upload only with permission. Keep the original bundles and receipts privately off-host. Record revision, URLs, time, browser, independent instructor access, D1–D6 and limits, including signed-out GitHub access.
12. On failure suspend the service. Revoke exposed credentials, restrict access and preserve required audit records privately. Use **Events → previous reviewed deploy → Rollback** only if its code and secrets are still approved; [rollback](https://render.com/docs/rollbacks) can restore earlier environment values and files. Otherwise redeploy a reviewed commit with fresh secrets. Verify the gate and steps 9–11 before sharing. If no safe revision exists, keep it suspended. After assessment remove access, secret files and the service under the agreed retention policy.

## Why this works and where it stops

- Render documents [native Python versions](https://render.com/docs/python-version), [port binding](https://render.com/docs/web-services#port-binding) and [WebSockets](https://render.com/docs/websocket). Streamlit uses the same port for HTTP and WebSockets; Render terminates TLS. The launcher binds `0.0.0.0:$PORT` (default 10000), leaves CORS/XSRF enabled and disables file watching, static file serving and detailed client exceptions.
- [Secret files](https://render.com/docs/configure-environment-variables#secret-files) have a combined 1 MB limit. Render mounts `/etc/secrets/tribunal-assets.json` and **also** makes it available in the service root on native runtimes. Never add a static server, public file browser or root archive endpoint. The launcher reads the absolute mount, checks the digest, restores a fixed allowlist under `assets/` and validates all profiles before serving. An absolute `TRIBUNAL_SECRET_DIR` can point to an equivalent private mount for testing. No nested secret filenames, source edits or build-time asset retrieval.
- [Free limits](https://render.com/docs/free): 512 MB RAM, 0.1 CPU, 750 instance-hours per workspace/month, 15 idle minutes before spin-down and roughly a minute to wake. Restarts, redeploys and spin-down lose filesystem changes. No persistent disk or shell. Build minutes and bandwidth are metered; excess may incur charges or suspension. Check usage, avoid paid upgrades and open ahead of assessment. No uptime guarantee or hosted capacity measurement.
- The access code protects the app content. It does not authenticate individual identities or protect every server endpoint from traffic. There is no built-in rate limiter. Only use this route if a shared secret is acceptable. Random session paths, disabled disk discovery and inline downloads limit result sharing. Files can remain until the instance is destroyed. Authorized viewers can copy what they see.

## Protected instructor live access

Render Free cannot retain the existing single-use permit reliably. **Never put an OpenRouter key on this demonstration service.** For a supervised live demonstration use the same app on a trusted persistent owner machine, loopback only, with the instructor present or observing through an approved private screen share. Independent remote paid access would require separately approved authenticated infrastructure, a persistent permit, restricted identity and rate limits. No such infrastructure is assumed.

Only with fresh spending and processing permission: use a dedicated non-resetting provider key restricted to the lesser of the approved remaining allowance and USD 0.50, no auto-refill, and an independent spending ledger. If a hard provider restriction cannot be enforced, leave live disabled. Never rely on estimates, session state or a temporary file to cap charges.

Inject server-side `OPENROUTER_API_KEY`, `OPENROUTER_MODEL=google/gemini-3.1-flash-lite`, `OPENROUTER_EVALUATOR_MODEL=google/gemini-3.5-flash`, `MAX_COST_USD` at or below that restriction, `MAX_CONCURRENCY=3`, `MAX_API_ATTEMPTS=50`, `MAX_OUTPUT_TOKENS=4000`, `MAX_REPAIRS=2`, `REQUEST_TIMEOUT_SECONDS=90`. Keep the default [V2 panel](../src/routing.py) and trusted endpoint. Set `PYTHON_DOTENV_DISABLED=1`, `TRIBUNAL_HOSTED=1`, a private persistent absolute `RUNS_DIR`, random `TRIBUNAL_ACCESS_CODE`, a separate random `TRIBUNAL_LIVE_CODE` (32+ characters each), and `TRIBUNAL_LIVE_PERMIT` pointing at a dedicated empty, disposable file on private persistent storage. **It is deleted before the start.** Set `TRIBUNAL_ALLOW_LIVE=1` only for that window. Run `.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501` locally. Use **Live execution**, keep review enabled, enter the separate authorization and confirm once. Afterward stop the server, disable live, revoke the key, remove any unused permit and reconcile receipts including failures before any further authorization. Never regenerate for storage recovery.
