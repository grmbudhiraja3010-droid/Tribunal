# Update the existing Tribunal Render service

Use the existing **Render Free Web Service**. It supports a code-gated demonstration, read-only access to two approved previous AI panels, and separately authorized live execution. Iteration 15 was tested offline; the agent did not deploy it or call OpenRouter.

## Before updating

1. Confirm rights to store the case and sanitized snapshots on Render, display them to authorized course users, and send the case and submissions to model providers for fresh runs. Obtain spending authorization before enabling live execution. Review the source revision; keep the private files below out of Git.
2. On the trusted computer, verify the [ten case files](architecture/ASSET_DISTRIBUTION.md). Preserve the deployed case bundle if unchanged. To prepare a bundle on a fresh authorized checkout, run `.\.venv\Scripts\python.exe -B -m src.hosted pack` at the root. The command refuses to overwrite an existing `runs/tribunal-assets.json`.
3. Calculate checksums from the exact local files:

   ```powershell
   (Get-FileHash .\runs\tribunal-assets.json -Algorithm SHA256).Hash.ToLowerInvariant()
   (Get-FileHash .\runs\deployment\v1-snapshot.json -Algorithm SHA256).Hash.ToLowerInvariant()
   (Get-FileHash .\runs\deployment\v2-snapshot.json -Algorithm SHA256).Hash.ToLowerInvariant()
   ```

   The two [verified Iteration 12 panels](iterations/14-protected-live-execution.md) were copied to `runs/deployment/`. They preserve submissions, citations, separate judgments, validations and measured costs. Private paths and unnecessary receipt fields were removed. The three secret files total **164,357 bytes** (limit 1 MB). Use these copies rather than raw bundles. Treat all three files as private.

## Render dashboard

4. Review, commit and push the approved source. Open the existing service at [dashboard.render.com](https://dashboard.render.com/). Preserve the branch, Python runtime, approved region, Free instance and one worker. Keep the root directory blank, automatic deploys and previews off.

   | Dashboard setting | Value |
   |---|---|
   | Build Command | `python -m pip install -r requirements-render.txt && python -m pip check` |
   | Start Command | `python -m src.hosted` |
   | Health Check Path | `/_stcore/health` |

5. In **Environment → Secret Files**, preserve `tribunal-assets.json`. Add **`v1-snapshot.json`** and **`v2-snapshot.json`**. Paste each exact UTF-8 file as a single line, without reformatting or appending a newline. Render mounts them at `/etc/secrets/<filename>`. Use the **Save only** option while assembling all settings, so the existing revision is not restarted with new live configuration.
6. In **Environment Variables**, preserve or set:

   | Name | Setting |
   |---|---|
   | `PYTHON_VERSION` | `3.13.7` |
   | `TRIBUNAL_HOSTED` | `1` |
   | `PYTHON_DOTENV_DISABLED` | `1` |
   | `TRIBUNAL_ACCESS_CODE` | Existing private random course password, 32+ characters |
   | `TRIBUNAL_ASSET_SHA256` | Existing digest of the unchanged case bundle |
   | `TRIBUNAL_V1_SHA256` | Digest of the exact V1 secret file |
   | `TRIBUNAL_V2_SHA256` | Digest of the exact V2 secret file |
   | `TRIBUNAL_ALLOW_LIVE` | Keep `0` until live authorization and spending checks are ready |

   Do not set `PORT`, `RUNS_DIR` or `TRIBUNAL_SECRET_DIR` on Render. The launcher binds `0.0.0.0:$PORT`, disables static serving, keeps CORS/XSRF protection and creates a private temporary root for new runs. Omit `OPENAI_API_KEY`, `TRIBUNAL_LIVE_PERMIT` and `TRIBUNAL_LIVE_CODE` from this service.
7. Save changes and choose **Manual Deploy → Deploy latest commit** on the **existing service**. Check the revision and logs, then open `/_stcore/health` on the assigned URL; expect `ok`. In two browser profiles test the course gate, both previous-result buttons and the offline workflow. Check dates and versions, separate judgments and downloads. Restart the service and confirm the previous results still open. A bad digest, missing file or invalid snapshot yields an unavailable message while the rest of the app can run. The checklist cannot establish WebSocket or browser access from an HTTP health check alone.

## Protected instructor live access

Use a limited **inference key** only if external processing and spending are authorized. OpenRouter documents that [`/key` and `/credits` have different permissions](https://openrouter.ai/docs/api/reference/limits): `/key` accepts standard keys and reports the key limit, remaining key allowance and applicable budget; `/credits` reports account-wide balance and rejects non-admin inference keys. A working `/key` therefore does not establish account credit access.

If the existing key is denied at `/credits`, ask the **account owner or organization administrator** to select or provision an eligible owner/admin-created inference key with a finite **non-resetting** cap no higher than the existing authorized limit and the original USD 5 project ceiling. Set that inference key as `OPENROUTER_API_KEY` in the existing Render service; preserve the other settings below. Never provision a management key. If no eligible inference key is authorized or the account check still fails, keep `TRIBUNAL_ALLOW_LIVE=0`; there is no key-only fallback. Check account funding, disable automatic top-ups during assessment, and stop other use of the key during review.

| Name | Setting for authorized live execution |
|---|---|
| `TRIBUNAL_ALLOW_LIVE` | `1` |
| `TRIBUNAL_INSTRUCTOR_CODE` | New private random password, 32+ characters, different from course code and API key |
| `OPENROUTER_API_KEY` | Existing or authorized replacement limited inference key with account-credit access, server-side only |
| `OPENROUTER_MODEL` | `google/gemini-3.1-flash-lite` |
| `OPENROUTER_EVALUATOR_MODEL` | `google/gemini-3.5-flash` |
| `MAX_COST_USD` | `0.50` |
| `MAX_CONCURRENCY` | `3` |
| `MAX_API_ATTEMPTS` | `50` |
| `MAX_OUTPUT_TOKENS` | `4000` |
| `MAX_REPAIRS` | `2` |
| `REQUEST_TIMEOUT_SECONDS` | `90` |
| `TRIBUNAL_LIVE_COOLDOWN_SECONDS` | `60` (allowable range 1–3600) |

Keep the default [V2 models](../src/routing.py) and trusted endpoint by omitting `OPENROUTER_V2_MODELS` and `OPENROUTER_BASE_URL`. Save and deploy after verifying the current release revision. Share the URL, course code and instructor code through authorized private channels. Ordinary course visitors can view previous runs and samples. A paid run requires the instructor code and explicit confirmation at each start. See [the walkthrough](USER_GUIDE.md#b-generate-a-fresh-ai-result).

At the start of each confirmed run, the server checks official [key information](https://openrouter.ai/docs/api/api-reference/api-keys/get-current-key) and [account credits](https://openrouter.ai/docs/api/api-reference/credits/get-credits), requiring that both cover the complete local limit. Budget up to USD 1.00 for two starts at USD 0.50 each; the second start uses a fresh check after the first. Applicable provider budget restrictions are respected; restricted grants are not counted. Missing data, inaccessible balance or insufficient headroom blocks generation. The client reserves pending charges, enforces the local limit and stops dispatch on incomplete or over-limit receipts. A process-wide single paid slot and cooldown apply across browser sessions. An incomplete run can still be billed. Reconcile uncertain receipts before any new start.

**Interpreting failures:** use **Live setup diagnostics** on **The case** for missing or invalid Render settings. Re-enter a course or instructor code only if that gate reports a problem. Hosted authorization is single-use within the server process; Render does not use the supervised local permit file. The preflight names `/key` or `/credits` for HTTP failures. During model execution, `401` means the provider rejected the credential, `402` signals a funding or spending hold, and `403` can indicate a model, policy, region or budget restriction. Check the saved sanitized result and the OpenRouter dashboard before another start. No provider response bodies or headers are shown.

**Shared-key limit:** the provider’s non-resetting limit is the durable control. Balance checks are point-in-time, and the local USD 0.50 reservation is an estimate rather than a provider-enforced per-execution guarantee. The local slot and cooldown do not span restarts, overlapping deploys or other machines using the same key. Do not deploy or use the key elsewhere during assessment. If the owner cannot verify the protections, keep `TRIBUNAL_ALLOW_LIVE=0`. This is a shared-code course gate without individual accounts.

## Storage, local rehearsal and rollback

- Render [secret files](https://render.com/docs/configure-environment-variables#secret-files) persist with the service configuration. Previous result buttons read fixed filenames directly from the mount, validate the exact digest and panel and never modify the files. The checksum establishes integrity against the configured bytes; recorded provenance was checked separately against the original executions. Imported files remain unverified. Only share authorized downloads.
- Render Free [spins down](https://render.com/docs/free) after 15 idle minutes, may take about a minute to wake and has 512 MB RAM, 0.1 CPU and no persistent disk. New results are session-specific. Download them before leaving; files can remain until the instance is destroyed. Restart erases temporary runs; it does not erase preserved secret files. Real Render capacity and paid execution were not measured in Iteration 14.
- For local snapshot review, set the two digest variables and run `.\.venv\Scripts\python.exe -m streamlit run app.py`. The local default is `runs/deployment/`; override with an absolute `TRIBUNAL_SNAPSHOT_DIR`. A hosted test can use an absolute `TRIBUNAL_SECRET_DIR` pointing to a private test mount containing all three files. Keep provider credentials absent or mock the network for rehearsals.
- To stop spending, set `TRIBUNAL_ALLOW_LIVE=0` and remove the OpenRouter key from the service. If access or files were exposed, suspend the service and revoke affected credentials. [Rollback](https://render.com/docs/rollbacks) via **Events** only to a reviewed revision and inspect the restored environment and secret files; rollback can restore their older values. Record the deployed revision, tested access, limitations and approved retention.
