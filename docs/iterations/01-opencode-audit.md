# Iteration 01 — OpenCode transition and independent audit

## Intent
Review the existing Tribunal implementation against the
official course specification and standing conditions.

## Existing baseline and context
The original iteration note identifies `89e9c2d` as the baseline for
earlier Codex and Antigravity development. The 19 December handoff
records an earlier state with no commits and an index-lock failure.
Git operations were excluded from this audit. The revision, first
commits and current publication status remain unverified.

## Decision
Use OpenCode for subsequent coding-agent development turns.
Preserve the existing work and disclose the earlier workflow.

## Specification and plan
Use the original TRB-JS-001 asset pack and Session 4 slides and notes
as the course reference. Compare the 44 numbered items and six
Definition of Done criteria with the specification, context, prior
engineering records and implementation. Run the offline suite and
mock flow, then check failure, isolation and installation assumptions.

## Acceptance criteria
Produce an evidence-based gap analysis and prioritized
remediation plan without changing application behaviour.

## Execution — 20 December 2026

This first OpenCode turn was an independent audit. I read all 25
slides and linked speaker notes, the pack and project documentation,
reviewed the backend, prompts, contracts, frontend and tests, and ran
offline probes. The two documentation outputs are this record and
[the initial audit](../audit/OPENCODE_INITIAL_AUDIT.md), including
the full requirements matrix, reproduction details and prioritized
actions. No implementation, test, original asset or presentation edits,
Git operations, live API calls, installs or key inspection. Private
mock outputs and disposable test directories were used.

## Actual verification

- Existing Windows `.venv`, Python 3.13.7. Disabled dotenv loading
  and cleared inherited provider key variables in the test processes.
- `.\.venv\Scripts\python.exe -m pytest -q -rs --tb=short`:
  **91 passed, 0 failed, 1 skipped, 22 subtests passed in 32.36 s**.
  The backend-absent fallback test skipped because the backend was
  available. `.\.venv\Scripts\python.exe -m pip check` found no broken
  requirements.
- `.\.venv\Scripts\python.exe main.py --mode mock`: private run
  `20261220T141317Z-4f7013d2f9` completed with four advocates and
  three separate judges. Frontend shape check passed, zero contract
  issues, all seven semantic statuses `not_run`.
- Additional checks outside pytest: all eight facts and seven profiles
  matched their original sections; recorded requests confirmed the
  advocate barrier and identical judge inputs. Twelve valid uploaded
  mock AppTests and 25 sequential backend mocks completed without
  unforced manifest errors. Standalone AppTest emitted a bare-mode
  context warning.

## Findings and remaining limitations

- Slide 8: D1 input, D2 isolation and D4 separate comparison **PASS**
  offline; D3 required outputs **PARTIAL**; D5 visible failure **FAIL**;
  D6 public repository and deployment **UNVERIFIED**. A retained
  result upload hid a new failure behind three old verdicts. Clearing
  the upload restored the failure and zero verdicts (audit P4).
- Holding a temporary manifest open reproduced Windows `PermissionError`
  (WinError 5). A forced final checkpoint failure left a completed
  result, a running manifest and no judge reports while the wrapper
  returned failure. The earlier intermittent incidents' cause is unknown.
- Deterministic validation accepted unsupported prose, an irrelevant
  citation and placeholder answers. A temporary install accepted empty
  and swapped profile extracts. A source export failed without ten
  private assets and ran after they were supplied using the existing
  environment. No fresh clone or clean dependency install was verified.
- First priority: verify genuine first commits and checkpoint documents
  by **22 December, 12:00** when authorized. Resolve rights and hosting
  privacy in parallel. Before **24 December, 23:59**, fix failure
  visibility and persistence, verify substantive outputs, rehearse
  installation and obtain independent evidence of authorized release.
  Live quality, evaluator accuracy, current browser usability and public
  access remain unverified. Historical records retain their original
  attribution and limitations.
