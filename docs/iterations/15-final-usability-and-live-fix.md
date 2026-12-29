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