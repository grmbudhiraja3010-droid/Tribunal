# Iteration 16 - Restricted OpenRouter Key Credit Compatibility

## Intent and Observed Issue

Support restricted instructor-issued OpenRouter inference keys on the deployed Render service without weakening spending protections or requiring a management key.

During deployed Version 2 testing (29 December 2026), live execution failed at preflight with `403 /credits`, while independent `GET /api/v1/key` verification showed `HTTP 200`, `Limit: USD 5`, `Remaining: USD 1.841139585`, and `Reset: null` (non-resetting cap).

## Revised Credit Policy and Safeguards

1. **Key Verification (`GET /api/v1/key`):** Preserved and mandatory (`src/hosted_credit.py`). Requires a finite, non-resetting key limit `<= USD 5`, `is_management_key` not `True`, and verified remaining key and applied-budget allowance covering the full `USD 0.50` run reservation.
2. **Account-Credit Visibility Denial (`GET /api/v1/credits`):** If `/credits` returns `HTTP 200`, account balance headroom (`total_credits - total_usage >= USD 0.50`) continues to be enforced. If `/credits` returns specifically OpenRouter's non-management-key `403` (`"Only management keys can fetch credits for an account"` or `"Only management keys can perform this operation"` with no spending metadata, no `openrouter_metadata`, and no `Retry-After` header), execution proceeds using the verified per-key and budget allowance.
3. **Fail-Closed Boundaries:** Authentication failures (`401`), insufficient allowance (`402`), unrecognized `403` denials or spending holds with metadata/retry headers, malformed JSON, missing/resetting limits, and network errors remain blocked before dispatch.
4. **Mid-Run Dispatch Protection:** `src/llm_client.py` stops queued dispatches (`RequestBudgetExceeded`) and retains reservations on generation `HTTP 402` (`APIStatusError`). Instructor authentication, concurrency (`3`), cooldown (`60s`), single-use hosted authorization, and receipt reconciliation remain unchanged.

## Offline Verification Results

- `tests/unit/test_hosted_credit.py`: **48 passed** (covers valid balances, restricted inference keys with both `/credits` `403` permission messages, exhausted key/budget allowances, missing/resetting limits, management-key rejection, provider spending-hold metadata/headers, malformed payloads, and queued dispatch stop on generation `402`).
- `tests/integration/test_protected_review.py`: **18 passed** (protected course/instructor gates, hosted live config, mock-never-substituted-for-live, and navigation).
- Full offline `pytest` suite (`--basetemp` redirected to scratch): **469 passed, 1 skipped, 22 subtests passed** (`test_frontend_graceful_fallback_when_backend_unavailable` skipped because backend is implemented).
- `pip check`: **No broken requirements found.**
- `git diff --check`: **clean** (no conflict markers or trailing whitespace errors).

## Limitations

- No live OpenRouter API call or Render deployment was performed by the agent.
- Because `403 /credits` hides pooled account balance from a non-management key, actual account-wide funding (`402`) and model-level permissions (`403`) are verified only when the owner runs one live execution on the deployed Render service.
