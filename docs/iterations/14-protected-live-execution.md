# Iteration 14 — Persistent results and protected live execution

## Intent

Enable the professor to independently inspect genuine
previous Tribunal executions and generate fresh AI
judgments through the existing deployed application.

## Existing baseline

Iteration 13 verified application startup,
Linux compatibility, hosted demonstration mode,
previous result inspection and release readiness.

The application is deployed on Render Free.

## Required features

1. Persistent access to genuine Iteration 12 V1 results.
2. Persistent access to genuine Iteration 12 V2 results.
3. Protected instructor-only live execution.
4. Continued offline demonstration functionality.
5. Clear distinction between historical AI results,
   newly generated results and offline examples.

## Architecture decisions

- Preserve the existing Streamlit application.
- Preserve the existing Render service.
- Preserve existing model assignments.
- Use authorized sanitized historical snapshots.
- Provision snapshots through Render Secret Files.
- Use the existing OpenRouter API key.
- Maintain provider-side spending protection.
- Preserve agent independence and validation.

## Financial controls

Maximum expenditure per live execution USD 0.50.

No unrestricted public AI execution.

No automatic paid execution.

No paid API calls during this development iteration.

## Acceptance criteria

- Previous V1 and V2 results remain accessible
  following application restarts.
- Historical inspection requires no model calls.
- Authorized instructors can generate fresh
  V1 and V2 results.
- Unauthorized visitors cannot consume credits.
- Historical and fresh results cannot be confused.
- Three judgments remain independent.
- Existing functionality remains operational.

## Verification

Automated regression tests, browser verification,
mocked hosted live execution, restart simulation,
secret-file validation and release instructions.

## Restrictions

No Git writes by the agent.
No deployment by the agent.
No credential exposure.
No unauthorized publication of course materials.
No modification of historical judgments.

## Detailed user guidance

Expand the existing How to Use section with
tab-by-tab instructions covering every important
control, expected output, navigation step,
execution mode and failure recovery.

Update both the in-app guide and README.

## Execution and verification

OpenCode verified clean owner plan `fee209a` after Iteration 13 implementation `514c012`. The owner reports the existing baseline is deployed on Render Free. Iteration 14 is local; no Git writes, deployment, real OpenRouter requests or cap changes occurred.

| Private deployment file | Source run | Size | Input / output tokens | Provider USD | Elapsed seconds |
|---|---|---:|---:|---:|---:|
| `runs/deployment/v1-snapshot.json` | V1.2 `20261228T203708Z-ed449a494c` | 47,262 bytes | 184,113 / 17,650 | 0.175974025 | 41.836 |
| `runs/deployment/v2-snapshot.json` | V2.1 `20261228T203543Z-cab43fe340` | 54,681 bytes | 162,886 / 19,422 | 0.139034530 | 62.100 |

Validated the finalized [Iteration 12 bundles](../verification/ITERATION_12_VERIFICATION.md#live-comparison) and matched the prior sanitized copies. Both were live, complete, same canonical case, four advocates, three independent judges, correct one/seven assignments and seven accepted reviews. Both preserved original citations, reasoning, verdicts, times and recorded charges. Removed the absolute run path, unnecessary outer metadata, and per-call reservation and transport counters; checked role reports against original bundle contents. Originals are untouched. With the existing 62,414-byte case bundle the deployment secret files total **164,357 bytes**. See [checksum commands and exact dashboard settings](../DEPLOYMENT.md).

The hosted launcher still uses `python -m src.hosted`. History reads fixed secret filenames, verifies exact checksums and reuses result validation. Missing or invalid history cannot replace the active result. Instructor execution requires the separate server-managed code and a one-submission authorization, fresh key and account checks, the existing generation/evaluation limits, a process-wide slot and cooldown. No unknown receipt is treated as a completed charge, and queued work observes a billing hold before dispatch. The existing shared key remains limited by the provider; the process does not reserve funds across runtimes or enforce a durable cumulative application budget.

Focused automated checks: **121 passed, 11 subtests passed**. Tests covered snapshot integrity and version/fixture rejection, independent sessions, live-disabled and missing keys, incorrect authorization, hosted V1/V2 with mocked OpenRouter responses, read-only key/credit response parsing, missed receipts and exhausted reservations, cooldown/concurrency, result replacement on credit denial and visible partial provider failure. See [user workflow](../USER_GUIDE.md) and the [README quick start](../../README.md#quick-start). Genuine hosted paid execution and rights review remain owner checks.

Render-compatible Linux check: a disposable WSL Python 3.13.7 environment installed `requirements-render.txt` and passed `pip check`. The unchanged launch command started twice on Linux on the supplied dynamic port, with HTTP 200 at `/` and `/_stcore/health`. Both approved snapshots were readable from the private mount after restart while missing live credentials kept paid execution unavailable.

Final offline suite: **437 passed, 1 skipped, 22 subtests passed in 52.76 s**. Backend-absent fallback was inapplicable. Both Windows CLI mock versions and `pip check` passed. Reviewed 397 local documentation links and anchors; `git diff --check` passed with Windows line-ending notices. No key pattern found in proposed release files, and all three private files are Git-ignored.

Chrome 159 with isolated local browser contexts verified the course gate, expanded guide, unchanged template download/upload, offline demonstration, both genuine historical panels and separate reports, instructor denial, sequential mocked live V1 and V2, sanitized run downloads, refresh and process restart. A rapid double-click cleared its confirmation and was rejected before dispatch; a new deliberate confirmation started V1. Exactly two mocked credit preflights and 28 mocked model responses were recorded. The browser used loopback; actual Render HTTPS/WebSockets, limits and paid access remain to be checked on the deployed revision.
