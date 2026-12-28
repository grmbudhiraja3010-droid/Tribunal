# Iteration 11 — Final engineering and release preparation

## Intent

Resolve remaining material reasoning and evaluator
defects and establish the simplest viable deployment
route for the completed Tribunal.

## Baseline

Iteration 10 completed both live Tribunal versions,
399 automated tests, browser verification, responsive
redesign and isolated dependency installation.

Remaining concerns are evidence interpretation,
contradictory evaluation, asset provisioning and
actual deployment.

## Decisions

- Preserve the current architecture and UI.
- Preserve current model assignments.
- Prioritize targeted corrections.
- Avoid unnecessary additional abstractions.
- Prefer the simplest compliant deployment.
- Use existing execution evidence.
- Minimize context and token consumption.

## Planned work

1. Correct recurring evidence interpretation errors.
2. Resolve contradictory evaluator handling.
3. Verify course submission requirements.
4. Establish deployment compatibility and asset handling.
5. Prepare exact deployment instructions.
6. Verify release documentation and audit traceability.

## Controls

Offline work only.
No paid model requests.
No deployment or publication.
No Git writes.
No framework migration.
No private material exposure.

## Acceptance criteria

Targeted regression tests pass.
Existing functionality remains intact.
Historical failures remain accurately documented.
Deployment blockers are explicitly identified.
The owner receives an actionable release procedure.

## Execution and verification · 29 December 2026

Clean pre-run baseline `ba07f5a`, following Iteration 10 implementation `7377e87`. OpenCode reviewed the two completed bundles and replayed the failed start from its saved evaluator responses. No provider calls, model reassignment, Git writes or deployment.

| Observed defect | Correction and scope |
|---|---|
| V1 Tyrion took credit for Jon's F15 plea; V1 Jon claimed no gain of power | Clarified speaker attribution and the decision-time limit in the evidence notes, generator and reviewer. Disavowal in F17 does not establish what Jon later gained. |
| V1 Mill treated F14 as a promise of massacres; both panels assumed institutional collapse; F16 was cited for weapon status | Separate the campaign and past conduct from a forecast, command from proof of collapse, and no attack from weapon status. Display these limits alongside the agreed evidence. |
| Grey Worm exposed prompt terminology; V2 Daenerys narrated herself in third person; V2 Kant's Q30 named Jon | Keep personal concessions in natural first-person language with no invented factual basis. Ask Daenerys to retain first person in her own account. Require a neutral, unnamed maxim and universal application in Q30. Five distinct alternatives and the original framework questions remain. |
| V1.1 reviewer returned violations alongside all-supported checks | Both captured sequences stopped after two responses on replay. Retry asks the evaluator to reconcile its checks and findings. Repeated contradictions leave review unavailable and the role withheld with no new participant repair. A corrected rejection and an unanchored referral retain their separate outcomes. No judging when any advocate is withheld. |

### Reviewer request size

The completed Iteration 10 panels reported 412,640 input/output tokens; evaluation accounted for $0.314751000 of $0.395030155 (79.7%). Rebuilt the 17 saved evaluation requests for those panels, preserving the full candidate, full assigned profile and identical ordered advocate submissions for judges. Keep exact facts once inside the case, point to them by ID, and remove copied admissions already in the profile and overlapping instructions. The wire schema is unchanged and was never duplicated in the messages. Evaluator correction retains only the latest invalid response; identical rejected participant candidates already stop before re-review. Keep full-candidate review after a changed repair because cross-field contradictions and changed implications can affect untouched passages.

| Message bodies only, same saved inputs | Before | After | Reduction |
|---|---:|---:|---:|
| UTF-8 bytes | 551,297 | 449,866 | 18.4% |
| Local `o200k_base` proxy tokens | 125,767 | 97,725 | 22.3% |

Counts join message bodies with a newline and exclude protocol framing and the unchanged schema. This is an offline comparison, not Gemini billing or a new quality measurement. The two genuine panels are unchanged historical evidence. Prompt corrections cannot establish that new participants will avoid the identified errors or that reviewer recall improves.

### Usability and release

Added first-visit guidance, clear free and paid actions, readable saved-run labels and advanced diagnostics. Directories without a result or manifest are ignored. Chrome 159 verified the new workflow at 1440, 1280, 768 and 390 px: template round-trip, invalid input, version selection, one result after a double-click, independent opinions, exports, refresh, saved result loading and the failed historic upload. In a separate hosted-mode loopback test two browser contexts needed access codes, had independent results, could not browse disk history or start a paid run, and received inline export links. The two README screenshots show a fictional bridge case rendered with the actual UI, without publishing course materials or saved submissions.

Focused rerun: **96 passed, two subtests passed** after correcting tab-separated fact deduplication and updating tests for renamed controls. Final complete offline suite: **401 passed, 1 skipped, 22 subtests passed in 108.04 s**; backend-absent fallback skipped because the backend was installed. `pip check`, V1 and V2 CLI mocks, and all three Iteration 10 bundle integrity loads passed. Local links, screenshot paths, the hosted configuration and `git diff --check` were checked; Git emitted Windows line-ending notices.

The [course record](../COURSE_COMPLIANCE.md#versions-and-comparison) distinguishes mandatory model routing and deployment from comparative design guidance. The [deployment runbook](../DEPLOYMENT.md) explains why an approved institutional host is preferred to Community Cloud for private provisioning. D3 remains partial; D6 remains blocked. The owner must confirm rights and reviewer access, review the release tree and history, provision the host and run the deployment checks. Paid execution remains closed. Stop for owner review.
