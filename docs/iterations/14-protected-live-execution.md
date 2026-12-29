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