# Iteration 04 — Live API verification

## Intent
Verify OpenRouter connectivity and structured model responses
before executing the complete Tribunal.

## Configuration
- Generation: Gemini 3.1 Flash Lite
- Evaluation: Gemini 3.5 Flash
- Total project budget: $5

## Acceptance criteria
- Successful authenticated API connection.
- Valid structured JSON response.
- API usage and cost recorded where available.
- No credential exposure.
- No full Tribunal execution during connectivity testing.

## Verification results — 23 December 2026

**Passed both synthetic checks.** Testing began at 12:06:53 UTC on baseline
`820c329`. OpenRouter authenticated both requests (HTTP 200), returned the
requested model IDs and reported `finish_reason: stop` for each.

| Test | Requested and returned model ID | Client latency | Prompt tokens | Completion tokens (reasoning included) | Total tokens | Actual cost (USD) |
|---|---|---:|---:|---:|---:|---:|
| Generation | `google/gemini-3.1-flash-lite` | 3,261 ms | 50 | 9 (0 reasoning) | 59 | $0.000026 |
| Evaluator | `google/gemini-3.5-flash` | 1,615 ms | 57 | 196 (191 reasoning) | 253 | $0.0018495 |
| **Total** | | | **107** | **205** | **312** | **$0.0018755** |

Costs are OpenRouter's reported `usage.cost` values, below the combined
$0.05 target. Subtracting them from the stated $5 project budget leaves
**$4.9981245** by calculation. The account balance was not queried.

### Method and scope

- Used the existing project `.venv` and OpenAI SDK 2.54.0 directly to avoid
  the application wrapper's retry loop. Sent exactly two sequential chat
  completions to OpenRouter over HTTPS, one per configured model. Each had a
  300-token output cap, a 45-second timeout, zero retries, no redirects and
  no provider fallback. Required parameter support and capped provider rates
  at $10 per million prompt tokens and $30 per million completion tokens.
- Used `response_format: json_schema` with `strict: true`. Each schema
  required one boolean and disallowed extra properties. Generation requested
  a true value (`ready`); evaluation checked whether 2 + 2 = 4 (`correct`).
  Both responses parsed as JSON, passed local Draft 2020-12 validation and
  contained the expected value. Latency measures one client call per model.
- No course materials were sent. No credentials or raw responses were
  printed or logged. Model settings were unchanged. Testing stopped after
  the second request; no Tribunal execution took place.

### Readiness

Both models were reachable and handled the small schemas. **A complete live
Tribunal remains unverified and requires separate authorization.** These
checks did not exercise the full role and evaluator schemas, orchestration,
repairs or substantive review. The evaluator used 191 reasoning tokens on
a simple question, so these measurements cannot establish a full-run cost
or suitable output cap. Before a full run, confirm external processing
rights, verify all seven profiles and budget for the full prompts, outputs,
reviews and possible retries.
