# Iteration 13 — Final submission readiness

## Intent

Complete the remaining release checks and ensure
the professor can understand, access and evaluate
the Tribunal through the submitted application
and public repository.

## Baseline

Iteration 12 demonstrated genuine live execution
of both versions, 411 passing automated tests,
deployment compatibility and measured reductions
in cost, latency and evaluator token consumption.

Substantive reasoning limitations remain documented.

## Objectives

- Verify the final repository against course rules.
- Ensure genuine historical results can be inspected
  through an authorized workflow.
- Verify Render startup and deployment configuration.
- Complete README and grading navigation.
- Prepare the final submission checklist.
- Preserve transparent limitations.

## Restrictions

No paid API calls.
No model changes.
No major redesign.
No unnecessary refactoring.
No unauthorized publication.
No Git writes or deployment by the agent.
No modification of historical live results.

## Acceptance

A first-time reviewer can understand the project,
operate the authorized application, inspect the
evidence and judgments, and locate the engineering
audit trail.

The owner receives exact final deployment and
submission instructions.

## Execution and verification

**29 December 2026 · ready for owner deployment; submission pending.** The owner committed plan `56d4d06` after Iteration 12 implementation `5d6b51b`. The working tree was clean. An unauthenticated GitHub check confirmed public `main` at `56d4d06`; the local baseline contained 27 commits. The [audit index](../audit/AUDIT_INDEX.md) preserves the sequence and identifies retrospective early records. No evidence was found that independently establishes timely checkpoint submission.

- **Course acceptance:** [D1–D6 and exact course sources](../COURSE_COMPLIANCE.md). The course requires genuine agent runs and an independently checkable deployed app. The checked sources do not expressly require fresh provider calls from the deployed instance. The project provides two genuine local panels and a code-gated host configuration with fixed demonstrations and authorized historical inspection. Instructor acceptance of that arrangement remains open.
- **Reviewer workflow:** Chrome 159 with two separate local hosted-mode contexts checked wrong-code denial, no paid action or shared run listing, separate V1/V2 offline examples and authorized uploads of the genuine completed V1 and V2 snapshots. Each showed four arguments, three separate judgments, review status and an unverified file label. Downloaded snapshots preserved the expected judgments and run identities. A partial snapshot showed two judgments and a failed slot with no verdict. Browser-selector corrections only; application behavior did not change.
- **Linux launch:** WSL Ubuntu x86-64, disposable Linux filesystem and CPython 3.13.7 environment. Installed `requirements-render.txt` with pip, passed `pip check` and rejected a mismatched digest with a sanitized error. The unmodified Render command `python -m src.hosted` provisioned the authorized bundle from a private test mount and bound `0.0.0.0` on the supplied `PORT`. Both `/` and `/_stcore/health` returned HTTP 200, with health body `ok`. V1 and V2 CLI mocks completed. Actual Render infrastructure, HTTPS/WebSockets and the Free memory/cold-start envelope still require the owner's remote check.
- **Offline regression:** Windows `.venv` `pip check` passed. Both CLI mocks completed. The complete suite ran once: **411 passed, 1 skipped, 22 subtests passed in 50.41 s**. The fallback test was inapplicable with the backend installed. The Session 9 slide 19 altered charge sheet was rejected before generation. No paid calls or result-file modifications.
- **Comparison and hygiene:** Recomputed the three README changes from the four finalized bundles: **20.3% less cost, 20.8% less evaluator input and 15.5% lower summed latency** for the completed pair. Both screenshots decoded. Checked tracked files and reachable history for private paths and common credential patterns; searched current source for exact agreed facts and machine-specific startup paths. No private file, raw run, exact fact or key pattern found; a synthetic Windows path is a test fixture. Pattern checks do not grant distribution rights. Changes were limited to canonical documentation and this record.

## Owner submission checklist

1. Confirm rights to provision the case on Render and to share and upload the snapshots privately. Confirm instructor acceptance of the gated, offline-plus-historical arrangement.
2. Stage, commit and push only the reviewed documentation files. Check the final revision and audit links while signed out.
3. Follow the [Render runbook](../DEPLOYMENT.md) with the prepared private asset bundle. Use the correct commit, no provider keys, and verify health and reviewer access from another browser or device.
4. Privately provide the assigned URL, course access code separately, and the two authorized completed snapshots. Verify input submission, both demonstrations, snapshot inspection, individual reports and visible failure. Keep original records private.
5. Submit the repository URL and deployed URL by **29 December 2026, 23:55 IST**. Record the revision, reviewer-access check and submission receipt. Disclose the substantive D3 limitations and hosted execution scope. If authorization or deployment fails, disclose the missing D6 evidence.
