# Iteration 03 · Failure visibility and result integrity

**20 December 2026 · Windows · offline.** See [plan and decisions](../iterations/03-result-integrity.md), [original audit](../audit/OPENCODE_INITIAL_AUDIT.md), [current requirements](TRACEABILITY.md) and [course evidence](../COURSE_COMPLIANCE.md). OpenCode started with a clean `main` at `5d8e30bf8589841da2f534dba8abf078e3a08c63`. Changes following that plan are uncommitted. The owner authorized frontend and backend work for this iteration.

## Reproduction before production changes

Only [test_result_integrity.py](../../tests/integration/test_result_integrity.py) and [test_storage_integrity.py](../../tests/unit/test_storage_integrity.py) were new when the baseline was tested. Ran the two modules with project Python, `-m pytest -q --tb=line --disable-warnings`: **57 failed, 2 passed** out of the initial 59 cases. This includes missing controls and parameterized variants of the same defect.

| Probe | Before | After |
|---|---|---|
| P4 / D5, E9 | With the actual upload widget populated, each injected backend result (success, failed advocate, failed judge) lost its run ID to the old upload. Inspection occurred automatically. Tests requesting the new button could not exercise that action yet. | Explicit **Inspect Uploaded Result** or **Load Selected Run**. In each state, all seven pages and reruns kept the new identity and notice. Judge counts were 3, 0 and 2 respectively. A real locked backend with an upload present showed an error and exported the failed ID and zero judgments. |
| P5 / E10 | Missing advocate, running or failed execution with rulings, identity substitutions, invalid references and conflicting states passed the old shape-only checks. Retaining a failed judge's output changed citations. | Reject contradictions, duplicate JSON keys, malformed files and missing mandatory data before activation. Cross-check submissions, validations, roles, permitted references and states. A valid partial file retains two rulings and a failed slot. A failed judge adds zero eligible judgments or citations. Direct report and snapshot checks with a retained rejected submission exclude its content. |
| P6 / E12 | Holding a Windows reader open denied replacement. Fixed temporary names collided across saves. A final lock could leave a result ahead of its manifest and reports. All 13 damaged-run variants remained discoverable. | Bounded filesystem retries, explicit storage errors and checked publication. Exclude missing or contradictory artifacts from the saved-run menu and recheck on selection. CLI inspection rejects incomplete records. |

### Intermediate failures and corrections

- First rerun: **58 passed, 1 failed**. Four sibling tasks each exhausted five replacements for the same injected validation-file fault. The phase now cancels siblings immediately and drains the tasks. An existing subset had **35 passed, 1 failed, 13 subtests passed**: a rejected result showed skipped slots without an explicit failed seal. Added the failed-execution label. A targeted follow-up passed 30 with one conditional skip.
- Added 17 cases and strengthened the result-write assertion. A 21-case selection produced **14 failed, 7 passed**. Ten modern metadata/input mutations passed unexpectedly. An interrupted folder lacked a warning, a rejected attempt could disappear, CLI inspection was absent, and result publication failure could leave a terminal success manifest. Added checks, an exclusion warning, read-only CLI inspection and a best-effort failed checkpoint after publication errors.
- Expanded focused run: **76 passed, 0 failed in 35.57 s**. Existing tests were left intact.

## Environment and full verification

Project `.venv`: Python 3.13.7, pytest 9.1.1, Streamlit 1.65.0, Pydantic 2.13.4, python-dotenv 1.2.2. `pip check` found no broken requirements. Set `PYTHON_DOTENV_DISABLED=1`, removed `OPENROUTER_API_KEY` and `OPENAI_API_KEY` in disposable processes and disabled Streamlit usage statistics. Used offline providers, no live requests or credential inspection. New verification runs used temporary directories; existing user runs were left in place.

Each full suite used a fresh process, temporary `RUNS_DIR`, `TEMP`, `TMP` and pytest base directory with `.\.venv\Scripts\python.exe -m pytest -q -rs --tb=short --show-capture=no -p no:cacheprovider --basetemp <temporary-path>`. The repeated backend and AppTest batches used independent temporary directories. Their counts exclude suite work and controlled failures.

| Consecutive suite | Passed | Failed | Skipped | Subtests passed | Time |
|---|---:|---:|---:|---:|---:|
| 1 | 167 | 0 | 1 | 22 | 60.98 s |
| 2 | 167 | 0 | 1 | 22 | 57.83 s |
| 3 | 167 | 0 | 1 | 22 | 55.82 s |

No intermittent test failure in these three runs. Each skipped `tests/integration/test_backend_contract_integration.py:45` because the backend was present and the absent-backend fallback was inapplicable. Existing seven-role isolation, advocate gating, content and evaluator repair limits, provider retry and concurrent request-budget checks ran in every suite.

### Dedicated execution samples

| Sample | Result | Checks |
|---|---|---|
| Sequential backend | **25/25** | 25 distinct finalized bundles; 175 calls, seven distinct roles per run. Reopened records matched returned results, seven `not_run` statuses each. All discoverable. |
| Additional CLI | **1/1** | `main.py --mode mock`, then `main.py --inspect-run DIRECTORY`; both returned zero. |
| Streamlit AppTest | **12/12** | Fresh sessions, real **Run Tribunal** button and backend, 12 distinct results. Sessions 2–12 first inspected the prior upload. Checked source, three seals, saved equality, page 7 preview, ID and rerender. Streamlit logged its bare-mode `ScriptRunContext` warning; no AppTest exception. |

Both normal batches monitored `Path.replace` for errors, including retried errors. **Zero spontaneous denials** and zero leftover `.tmp` files in those batches. Separate checks with one rejected judge preserved the other two reports. With all judges rejected, reopening returned `FAILED`, zero rulings and zero reports.

## Windows locks and interruption

`src/storage.py` writes one unique temporary sibling per save, closes it and retries only replacement for WinError 5, 32, 33 or `EBUSY`. Delays are 10, 20, 40 and 80 ms, at most five attempts. An access denial can be persistent; exhaustion reaches the caller. Disk-full faults were attempted once. Cleanup is best effort. Private attempt and checkpoint records remain available when finalization fails.

| Controlled experiment | Observation |
|---|---|
| Real reader released after first denied final manifest replacement | WinError 5 once; previous manifest `RUNNING`, then `COMPLETED`. Three reports, published result, seven calls. |
| Real reader held on every final replacement | WinError 5 five times. Last readable manifest `RUNNING`; three private reports, no published result. Wrapper `FAILED` with stage and code, no rulings. Seven calls. |
| Injected transient denial | Two `EBUSY` failures then success on the third replacement; seven distinct role calls. |
| Persistent and interrupted writes | Injected snapshot, manifest, attempt, validation, advocate checkpoint, report and result faults. No incomplete bundle published as a success. Nonzero CLI exit and explicit frontend storage diagnosis. |
| Concurrent writers, separate diagnostic | Four threads intentionally targeted one disposable JSON file. The first probe mistakenly synchronized retries too and timed out with `BrokenBarrierError`. Synchronizing only the first attempts gave four unique temporaries, attempts 1/1/2/3, three recovered WinError 5 denials, one intact final JSON and zero temporary files. The normal orchestrator has one writer per run directory. |

The result is published last. A terminal manifest by itself is provisional. A caught result-write failure attempts to mark the manifest failed; abrupt interruption can prevent that. Discovery and `--inspect-run` require the full consistent bundle, including the expected reports. A failed or partial model outcome can be saved and inspected as such. A storage failure withholds the bundle. No automatic resume, model replay, cross-process ordering guarantee or power-loss durability claim.

## Scope of findings

- **D5, E9, E10, E12: PASS in the tested offline scope.** The UI warning and explicit inspection action separate older files from current execution. The same judgment eligibility rule applies to displayed decisions, evidence, counts and report content.
- **E13: UNVERIFIED.** These experiments establish reproducible mechanisms. The [historical failures](2026-12-19-frontend-fixes.md) lack a trace identifying a process or handle. Capture sanitized operation, file category, OS code and owner evidence if the error recurs.
- Legacy standalone files can be inspected using their available status and records. The compatibility inventory can list them; the app's finalized-run selector and CLI require a complete directory. Standalone uploads cannot prove persistence, provenance, live execution or semantic support. Rerenders within a session retain the selection. A new session starts with the illustration and no active judgments.
- No new browser, hosted, live-model, clean-install or independent release checks. Shared local history requires a trusted workspace. P2, P7 and P8, rights review and session isolation remain open.

## Documentation and scope

All 149 local links across 33 Markdown files resolved. Table widths, the 33 specification and traceability IDs, 44 rubric IDs and six course rows matched. Git status listed 10 Python and 11 Markdown files, five new and 16 modified. The only credential-pattern match was the existing bearer-token redaction expression in `ui/data_service.py`. This limited scan does not certify release history. HEAD remained at the pre-run plan. No edits to the original audit, QA reports, original course materials, prompts, dependency files or existing tests.
