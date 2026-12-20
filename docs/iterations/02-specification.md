# Iteration 02 — Specification and context refinement

## Intent

Improve the precision, testability and traceability of the
Tribunal specification and coding-agent context following
the independent OpenCode audit.

## Context

Reference:
- SPECIFICATION.md
- AGENTS.md
- docs/audit/OPENCODE_INITIAL_AUDIT.md
- docs/iterations/01-opencode-audit.md
- Original Tribunal asset pack
- Session 4 presentation and speaker notes

## Findings addressed

- C1: Specification precision and testability.
- C2: Context file accuracy.
- C3: Repository history and checkpoint evidence.
- C4: Engineering audit trail.
- C5: Consistency of reviewer documentation.

## Plan

1. Review existing requirements and acceptance criteria.
2. Distinguish structural and semantic verification.
3. Specify behaviour for previously discovered failures.
4. Update coding-agent context and setup instructions.
5. Reconcile current documentation with historical records.
6. Improve requirement-to-verification traceability.
7. Create a concise repository entry point for evaluators.

## Acceptance criteria

- Mandatory and optional requirements are distinguishable.
- Requirements have observable acceptance criteria.
- Known defects remain explicitly documented.
- Historical reports retain their original attribution.
- Current implementation status is accurately represented.
- Documentation links are valid.
- Application behaviour remains unchanged.

## Execution — 20 December 2026

OpenCode reviewed the first audit, earlier project, architecture, QA and verification records, original pack, and the 25 Session 4 slides with associated notes. This turn refined documentation only. The implementation remains earlier Codex and Antigravity work. The plan above was already recorded in `a72aeab`; this execution record is a subsequent working-tree edit.

### Changes and decisions

| Finding | Changed files and reason |
|---|---|
| C1 | Revised [SPECIFICATION.md](../../SPECIFICATION.md) and created [SEMANTIC_RUBRIC.md](../verification/SEMANTIC_RUBRIC.md). Retained PROF-01 through PROF-10 and ENG-01 through ENG-18. Added ENG-19 through ENG-23 for profile identity, result precedence, import consistency, private installation and hosting boundaries. R01–R44 distinguish fact preservation, open issues, required outputs and role questions. |
| C2 | Revised [AGENTS.md](../../AGENTS.md). Made the owner-prepared pre-run commit mandatory, documented credential-free mock configuration, storage differences, ownership and known failures. |
| C3 | Reconciled [SESSION_HANDOFF.md](../SESSION_HANDOFF.md) with read-only Git evidence. The baseline exists locally; later history supersedes the earlier no-commit snapshot. Reviewer access and submission remain unverified. |
| C4 | Created [AUDIT_INDEX.md](../audit/AUDIT_INDEX.md) and updated this [iteration record](02-specification.md). Linked seven workflow stages to decisions, evidence and revisions. Retained retrospective limits and earlier failures. |
| C5 | Created [README.md](../../README.md); updated [COURSE_COMPLIANCE.md](../COURSE_COMPLIANCE.md), [OVERVIEW.md](../architecture/OVERVIEW.md) and [TRACEABILITY.md](../verification/TRACEABILITY.md). Separated current evidence from historic claims and planned behavior. |

**Decisions:** human inspection is required for substantive sign-off; the optional evaluator cannot certify truth. Open questions are deliberation prompts. A new run owns the view until a later explicit inspection; a complete run requires consistent saved artifacts. These are acceptance conditions. No new application behavior is claimed.

## Verification

- Local `main` started clean at `a72aeabda670342b1e860f1cbbe665919f6618d7`. Read-only status, log, HEAD, branch and tracked-file checks confirmed `89e9c2d`, `6d7a814`, `fd0c9e4` and `a72aeab`. Path history traces both original checkpoint documents to the baseline. No Git writes, publication or deployment checks.
- Windows project `.venv`, dotenv loading disabled, inherited provider credentials cleared in disposable processes. `.\.venv\Scripts\python.exe -m pytest -q -rs --tb=short` → **91 passed, 0 failed, 1 skipped, 22 subtests passed in 24.78 s**. `tests/integration/test_backend_contract_integration.py:45` skipped the backend-absent fallback because the backend was installed. `pip check` reported no broken requirements.
- `.\.venv\Scripts\python.exe main.py --mode mock` → private run `20261220T144356Z-9601c4141a`. Frontend load and shape validation succeeded, zero contract issues, four advocates, three displayable judges, three reports, completed result and manifest, seven `not_run` semantic statuses. No live or new browser checks.
- Documentation checks: 122 inline links across 31 Markdown files resolved locally; no table-width mismatches. Specification and traceability each contained the same 10 PROF and 23 ENG rows exactly once. Rubric R01–R44 matched the original numbering. All six course statuses matched their PROF rows. Reviewed current summaries for stale Git, test and readiness claims; dated reports remain historical.
- Scope and privacy: Git status showed only the ten Markdown files listed above (three new, seven modified). A before/after digest over 72 implementation, contract, test, prompt, dependency and private source files matched. The ten edited documents had zero matches for common credential patterns and zero normalized 12-word overlaps with the private pack or slide/notes text. These limited checks cannot certify release history or distribution rights. No `.env` content accessed.

## Remaining issues and recommended next iteration

The [initial audit](../audit/OPENCODE_INITIAL_AUDIT.md) remains unchanged. D1, D2 and D4 have offline evidence; D3 remains PARTIAL, D5 FAIL and D6 UNVERIFIED. C1–C5 now have documented follow-up; the early history remains incomplete and the revised files have no delivery revision in this turn. No independent review or checkpoint acceptance is inferred.

Prioritize P4/P5 with the frontend owner: write failing tests for an old upload masking a new failure, inconsistent imports and failed-role citations, then correct all views and exports. Next address P6 interrupted persistence and P8 exact profiles. Retain P2 semantic review, P7 authorized setup, session isolation, live quality and release verification as open work. The cause of earlier intermittent Windows errors remains unknown.
