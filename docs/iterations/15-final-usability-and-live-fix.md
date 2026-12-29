# Iteration 15 — Final usability and live execution fixes

## Intent

Resolve issues identified during owner testing of
the deployed Tribunal application.

## Observed issues

- Live V1 execution encountered a permission
  or token-related error.
- Redundant Tribunal configuration controls
  appear across multiple tabs.
- Changing versions does not immediately switch
  displayed historical results.
- Offline evaluation status is confusing.

## Required changes

1. Diagnose hosted live execution failure.
2. Verify OpenRouter credential permissions
   and balance-check compatibility.
3. Preserve financial and authentication controls.
4. Provide historical V1/V2 result switching
   across results tabs.
5. Preserve fresh results during navigation.
6. Improve execution and evaluation status labels.
7. Remove redundant execution forms.
8. Update user guidance.

## Verification

Use targeted regression tests and mocked browser
tests. Verify authorization failures, historical
switching and hosted execution behaviour.

## Restrictions

No paid model requests.
No unauthorized provider access.
No Git writes by agent.
No deployment.
No weakening of financial controls.
No model replacements.

## Execution and diagnosis

Confirmed a clean owner plan at `1bf119d` after Iteration 14 implementation `ad68b9a`. The owner reported a deployed V1 failure without the sanitized status or failing stage. The actual cause and current allowance remain unverified; no OpenRouter API was called.

The deployed launcher loads server settings and rejects legacy file-permit configuration. The app gates course access, validates the charge sheet and checks instructor authorization, confirmation, slot and cooldown. The execution wrapper consumes the server-side authorization once, checks `/key` and `/credits`, and dispatches only if both checks succeed. The existing case and seven profiles still pass the backend preflight before request generation.

Verified against OpenRouter’s [credit and budget documentation](https://openrouter.ai/docs/api/reference/limits): a standard inference key can read `/key`, which describes per-key allowance and applied budgets. `/credits` reports account-wide credit and can return 403 for non-admin inference keys. An eligible owner/admin-created inference key can support both checks. No management key or key-only fallback is used. This reproduces a plausible failure before model dispatch; successful course login does not diagnose provider permissions. Distinct safe messages now identify configuration, instructor, server authorization and upstream failures. Model-request 401/402/403 responses are separately reported in the finalized result, with no raw provider bodies or retries on these denials.

The case is the only setup tab. Result controls open authorized history in place, and **Return to Fresh Result** restores the latest completed or partial live panel in that session. The active-result banner adds evaluation; offline fixtures are labeled as such. No history files, case input, routing, prompts, estimator ceilings, or independence rules changed.

Targeted suite: **126 passed, 11 subtests passed**. Mocked preflight and model-dispatch failures distinguish 401/402/403 and preserve failure artifacts. Authorization tests include invalid instructor and supervised permit, missing configuration, exhausted key/account funds and single-use authorization. Navigation tests retained upload and storage-failure regressions through the new Case entry point. See the [Runbook](../DEPLOYMENT.md#protected-instructor-live-access).

Chrome 159 verified all four tabs, history switching without provider calls, case-only settings, offline evaluation labels, instructor denial, a mocked `/credits` 403 with zero generation, and a successful mocked fresh V1. Returning from history restored that same run and download across each results tab. Initial browser verification caught a one-render delay in the restore control; the regression now checks restoration after a single history selection. Both private snapshot checksums matched Iteration 14.

Final full offline suite: **448 passed, 1 skipped, 22 subtests passed in 56.69 s**. The backend-absent fallback was inapplicable. The initial full pass surfaced a smoke test that still tried to configure execution from a results tab; it now verifies the dedicated Case entry point. Both CLI mock versions, `pip check`, 402 local links and `git diff --check` passed.

The last verified key allowance was USD 1.841139585 after [Iteration 12](../verification/ITERATION_12_VERIFICATION.md#live-comparison). It is historical, may have changed, and is not the OpenRouter account balance.
