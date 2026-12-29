"""Data loading, contract inspection, backend delegation, and report generation for Tribunal UI."""

from __future__ import annotations

import asyncio
from copy import deepcopy
import csv
import importlib
import io
import json
import os
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Tuple

from src.result_integrity import check_result, eligible
from src.storage import StorageError, load_stored_result, read_json
from ui.asset_loader import ADVOCATE_ORDER, JUDGE_ORDER, VALID_EVIDENCE_IDS, AssetPack
from ui.safety import LiveConfigurationError, consume_hosted_start, hosted, hosted_live_settings

ALLOWED_RUN_STATUSES = ("completed", "incomplete", "failed")
ALLOWED_EXECUTION_STATES = ("PENDING", "RUNNING", "COMPLETED", "PARTIAL_FAILURE", "FAILED")
ALLOWED_AGENT_STATES = ("PENDING", "RUNNING", "COMPLETED", "FAILED", "SKIPPED")
ALLOWED_VERDICTS = ("JUSTIFIED", "NOT JUSTIFIED")
ALLOWED_CLAIM_KINDS = (
    "FACT",
    "INFERENCE",
    "PREDICTION",
    "COUNTERFACTUAL",
    "NORMATIVE",
    "PROFILE_CONCESSION",
)
ALLOWED_SEMANTIC_STATUSES = ("not_run", "passed", "failed", "error")


def get_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_json_file(path: Path) -> Dict[str, Any]:
    if path.name == "result.json":
        return load_stored_result(path)
    return read_json(path)


def validate_result_input(value: Any) -> Tuple[bool, str]:
    """Reject malformed and contradictory files before activation."""
    if not isinstance(value, dict):
        return False, "A result must be a JSON object."
    try:
        check_result(value)
    except (ValueError, TypeError, RecursionError):
        return False, "Result rejected: inconsistent state, role, evidence or result format."
    return True, "Result format is valid; its provenance is unverified."


def load_example_run(repo_root: Optional[Path] = None) -> Dict[str, Any]:
    """Load contracts/example_run.json (structural illustration only)."""
    root = repo_root or get_repo_root()
    return load_json_file(root / "contracts" / "example_run.json")


def load_contracts(repo_root: Optional[Path] = None) -> Dict[str, Dict[str, Any]]:
    """Load JSON schemas from contracts/."""
    root = repo_root or get_repo_root()
    contracts_dir = root / "contracts"
    contracts: Dict[str, Dict[str, Any]] = {
        "advocate": load_json_file(contracts_dir / "advocate_schema.json"),
        "judge": load_json_file(contracts_dir / "judge_schema.json"),
        "validation": load_json_file(contracts_dir / "validation_schema.json"),
    }
    cs_path = contracts_dir / "charge_sheet_schema.json"
    if cs_path.exists():
        contracts["charge_sheet"] = load_json_file(cs_path)
    return contracts


def get_charge_sheet_template() -> Optional[Dict[str, Any]]:
    """Fetch canonical TRB-JS-001 charge-sheet template from backend if available."""
    try:
        ev = importlib.import_module("src.evidence")
        fn = getattr(ev, "charge_sheet_template", None)
        if callable(fn):
            return fn()
    except Exception:
        return None
    return None


def validate_charge_sheet_input(submission: Any) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Validate user-submitted charge-sheet input before any provider/model call.

    Returns (is_valid, message, normalized_case_or_none).
    Rejects result JSONs, altered facts, altered charge sheet, wrong case_id, and extra fields.
    """
    if submission is None:
        return False, "No charge-sheet input supplied.", None
    if not isinstance(submission, dict):
        return False, "Charge-sheet input must be a JSON object.", None
    if "run_id" in submission and "advocates" in submission:
        return (
            False,
            "Rejected: this file is a Tribunal result artifact (`result.json`), not a `tribunal_charge_sheet` input.",
            None,
        )

    try:
        ev = importlib.import_module("src.evidence")
        accept_fn = getattr(ev, "accept_charge_sheet", None)
        if callable(accept_fn):
            accepted = accept_fn(submission)
            return True, "Accepted: canonical TRB-JS-001 charge sheet and F11–F18 wording verified.", accepted
    except Exception:
        return False, "Charge-sheet validation failed. Use the original template with unchanged facts and fields.", None

    return False, "Backend input validator `src.evidence.accept_charge_sheet` is unavailable.", None


def make_failed_run_payload(
    mode: str,
    error_message: str,
    run_id: str = "execution-failed",
) -> Dict[str, Any]:
    """Build an explicit fail-closed RunResult-shaped error payload.

    Never substitutes example_run.json or mock results on execution errors or live failures.
    """
    return {
        "run_id": run_id,
        "mode": mode if mode in ("mock", "live") else "mock",
        "status": "failed",
        "execution_state": "FAILED",
        "agent_states": {rid: "FAILED" for rid in ADVOCATE_ORDER} | {rid: "SKIPPED" for rid in JUDGE_ORDER},
        "case_id": "TRB-JS-001",
        "advocates": {},
        "judges": {},
        "validations": {},
        "error": error_message,
        "audit": {
            "evidence_hash": None,
            "judge_input_hash": None,
            "usage": None,
            "model": None,
        },
    }


def _runs_dir(repo_root: Optional[Path]) -> Path:
    root = repo_root or get_repo_root()
    if root == get_repo_root() and os.environ.get("RUNS_DIR"):
        return Path(os.environ["RUNS_DIR"])
    return root / "runs"


def discover_run_files(repo_root: Optional[Path] = None, *, finalized_only=False, excluded=None, summaries=None) -> List[Path]:
    """Inventory local results. The UI only offers fully checked run directories."""
    candidates = []
    for folder in _runs_dir(repo_root).glob("*"):
        path = folder / "result.json"
        try:
            if not folder.is_dir():
                continue
            if not path.is_file() and not (folder / "manifest.json").is_file():
                continue
            # Retain legacy standalone inventory for older callers. Such files
            # have no lifecycle and cannot be opened as a finalized local run.
            if not finalized_only and not (path.parent / "manifest.json").exists():
                data = read_json(path)
                if isinstance(data, dict) and not {"execution_state", "agent_states"} & data.keys():
                    check_result(data)
                    candidates.append((path.stat().st_mtime, path))
                    continue
            data = load_stored_result(path)
            candidates.append((path.stat().st_mtime, path))
            if summaries is not None:
                summaries[path] = (data['audit'].get('started_at'), data['audit'].get('version'),
                                   data['mode'], data['execution_state'])
        except (OSError, ValueError, TypeError, RecursionError):
            if excluded is not None:
                excluded.append(folder.name)
            continue
    return [p for _, p in sorted(candidates, reverse=True)]


def discover_run_audit_artifacts(run_id: str, repo_root: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Inspect non-result audit/log artifacts under runs/<run_id>/ if present."""
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", run_id)
            or run_id in ("example-not-a-real-run", "execution-failed")):
        return []
    run_dir = _runs_dir(repo_root) / run_id
    if not run_dir.exists() or not run_dir.is_dir():
        return []

    artifacts: List[Dict[str, Any]] = []
    for path in sorted(run_dir.rglob("*")):
        if not path.is_file() or path.name == "result.json" or path.suffix == ".tmp":
            continue
        rel = str(path.relative_to(run_dir)).replace("\\", "/")
        content_preview = ""
        parsed_json: Optional[Any] = None
        try:
            raw = path.read_text(encoding="utf-8", errors="replace")
            content_preview = raw[:4000]
            if path.suffix.lower() == ".json":
                parsed_json = json.loads(raw)
        except Exception as exc:
            content_preview = f"<unreadable: {exc}>"
        artifacts.append(
            {
                "name": rel,
                "path": str(path),
                "size_bytes": path.stat().st_size,
                "preview": content_preview,
                "parsed": parsed_json,
            }
        )
    return artifacts


def is_backend_available() -> bool:
    """Check whether src.orchestrator.run_tribunal is importable without executing models."""
    try:
        mod = importlib.import_module("src.orchestrator")
        return callable(getattr(mod, "run_tribunal", None))
    except Exception:
        return False


def _sanitize_error_message(exc: Exception) -> str:
    """Avoid accidentally echoing credential strings or secrets in UI error notices."""
    return type(exc).__name__


def try_run_backend_tribunal(
    mode: str = "mock",
    semantic_review: bool = False,
    repo_root: Optional[Path] = None,
    charge_sheet: Optional[Dict[str, Any]] = None,
    provider: Any = None,
    version: str = "v1",
    runs_dir: Optional[Path] = None,
    progress=None,
) -> Tuple[Dict[str, Any], str]:
    """Delegate execution to src.orchestrator.run_tribunal.

    Validates charge_sheet before any provider creation or model call.
    On any error or live failure, returns an explicit FAILED run payload and NEVER
    substitutes example_run.json or mock results.
    """
    if mode not in ("mock", "live"):
        msg = f"Unsupported execution mode: {mode}"
        return make_failed_run_payload("mock", msg), msg

    if mode == "mock" and semantic_review:
        msg = "Semantic review cannot be enabled in mock mode."
        return make_failed_run_payload(mode, msg), msg

    hosted_paid = mode == "live" and hosted()
    if hosted_paid:
        try:
            consume_hosted_start()
        except PermissionError as exc:
            return make_failed_run_payload(mode, str(exc)), str(exc)

    if charge_sheet is not None:
        valid_cs, cs_msg, _ = validate_charge_sheet_input(charge_sheet)
        if not valid_cs:
            return make_failed_run_payload(mode, cs_msg), cs_msg

    try:
        orchestrator = importlib.import_module("src.orchestrator")
        run_tribunal_fn = getattr(orchestrator, "run_tribunal", None)
        if not callable(run_tribunal_fn):
            msg = "Backend src.orchestrator.run_tribunal is unavailable."
            return make_failed_run_payload(mode, msg), msg
    except Exception as exc:
        msg = f"Backend import failed ({_sanitize_error_message(exc)})."
        return make_failed_run_payload(mode, msg), msg

    settings_obj: Any = None
    target_runs_dir = runs_dir or _runs_dir(repo_root)
    for mod_name, cls_name in (
        ("src.config", "Settings"),
        ("src.settings", "Settings"),
        ("src.models", "Settings"),
    ):
        try:
            cfg_mod = importlib.import_module(mod_name)
            cls = getattr(cfg_mod, cls_name, None)
            if cls is not None:
                settings_obj = hosted_live_settings(version) if hosted_paid else cls(
                    mode=mode,
                    version=version,
                    semantic_review=semantic_review,
                    runs_dir=target_runs_dir,
                )
                if runs_dir is not None and settings_obj.runs_dir != target_runs_dir:
                    from dataclasses import replace
                    settings_obj = replace(settings_obj, runs_dir=target_runs_dir)
                break
        except LiveConfigurationError as exc:
            return make_failed_run_payload(mode, str(exc)), str(exc)
        except Exception as exc:
            msg = f"Configuration failed ({_sanitize_error_message(exc)})."
            return make_failed_run_payload(mode, msg), msg

    if settings_obj is None:
        settings_obj = {"mode": mode, "semantic_review": semantic_review}

    if hosted_paid:
        from src.hosted_credit import require_credits
        try:
            require_credits(settings_obj)
        except PermissionError as exc:
            return make_failed_run_payload(mode, str(exc)), str(exc)

    try:
        coro = run_tribunal_fn(settings_obj, provider=provider, charge_sheet=charge_sheet,
                               **({'progress': progress} if progress else {}))
        result = asyncio.run(coro)
        if hasattr(result, "model_dump"):
            try:
                data = result.model_dump(mode="json")
            except TypeError:
                data = result.model_dump()
        elif hasattr(result, "dict"):
            data = result.dict()
        elif isinstance(result, dict):
            data = result
        else:
            msg = f"Unexpected RunResult type from backend: {type(result).__name__}"
            return make_failed_run_payload(mode, msg), msg

        valid, reason = validate_result_input(data)
        if not valid or data.get("mode") != mode:
            msg = reason if not valid else "Backend returned a different execution mode."
            return make_failed_run_payload(mode, msg), msg
        if data.get("audit", {}).get("version", "v1") != version:
            msg = "Backend returned a different Tribunal version."
            return make_failed_run_payload(mode, msg), msg
        exec_state = data.get("execution_state") or str(data.get("status", "")).upper()
        if exec_state in ("FAILED", "PARTIAL_FAILURE") or data.get("status") in ("failed", "incomplete"):
            notice = f"Backend Tribunal run ended in state `{exec_state}` ({data.get('error') or 'see validation details'})."
        else:
            notice = f"Backend Tribunal run `{data.get('run_id', '')}` completed in `{mode}` mode."
        return data, notice
    except StorageError as exc:
        msg = str(exc)
        return make_failed_run_payload(mode, msg, exc.run_id or "execution-failed"), msg
    except Exception as exc:
        msg = f"Backend execution failed ({_sanitize_error_message(exc)})."
        return make_failed_run_payload(mode, msg), msg


def word_count(text: str) -> int:
    """Count whitespace-delimited words consistently."""
    if not text:
        return 0
    return len(re.findall(r"\S+", text.strip()))


def sentence_count_estimate(text: str) -> int:
    """Estimate sentence count for display diagnostics."""
    if not text or not text.strip():
        return 0
    parts = [p.strip() for p in re.split(r"[.!?]+", text.strip()) if p.strip()]
    return len(parts)


def is_role_validated(run_data: Dict[str, Any], role_id: str) -> bool:
    return eligible(run_data, role_id)


def is_judgment_displayable(run_data: Dict[str, Any], role_id: str) -> bool:
    """Never present failed, skipped, unvalidated or blocked judge output."""
    return role_id in JUDGE_ORDER and eligible(run_data, role_id)


def result_for_display(run_data: Dict[str, Any]) -> Dict[str, Any]:
    """Keep failed judge submissions out of displayed and exported snapshots."""
    safe = deepcopy(run_data)
    judges = safe.get("judges")
    if isinstance(judges, dict):
        for role in list(judges):
            if not is_judgment_displayable(run_data, role):
                del judges[role]
    return safe


def collect_evidence_citations(run_data: Dict[str, Any]) -> Dict[str, List[Dict[str, str]]]:
    """Map evidence IDs (and any unknown IDs) to citing roles and locations."""
    citations: Dict[str, List[Dict[str, str]]] = {fid: [] for fid in VALID_EVIDENCE_IDS}

    def _record(ev_id: str, role_id: str, role_type: str, source: str, snippet: str) -> None:
        citations.setdefault(ev_id, []).append(
            {
                "role_id": role_id,
                "role_type": role_type,
                "source": source,
                "snippet": snippet[:180],
            }
        )

    advocates = run_data.get("advocates") or {}
    for role_id, sub in advocates.items():
        if not isinstance(sub, dict):
            continue
        for idx, arg in enumerate(sub.get("arguments") or [], start=1):
            if isinstance(arg, dict):
                for ev_id in arg.get("evidence_ids") or []:
                    _record(str(ev_id), role_id, "advocate", f"argument #{idx}", str(arg.get("text", "")))
        audit = sub.get("audit") or {}
        for idx, claim in enumerate(audit.get("claims") or [], start=1):
            if isinstance(claim, dict):
                for ev_id in claim.get("evidence_ids") or []:
                    _record(str(ev_id), role_id, "advocate", f"audit.claim #{idx} ({claim.get('kind', '?')})", str(claim.get("text", "")))
        for alt in audit.get("alternatives") or []:
            if isinstance(alt, dict):
                for ev_id in alt.get("evidence_ids") or []:
                    _record(str(ev_id), role_id, "advocate", f"audit.alternative ({alt.get('name', '?')})", str(alt.get("feasibility", "")))

    judges = run_data.get("judges") or {}
    for role_id, sub in judges.items():
        if not is_judgment_displayable(run_data, role_id):
            continue
        for idx, reason in enumerate(sub.get("reasons") or [], start=1):
            if isinstance(reason, dict):
                for ev_id in reason.get("evidence_ids") or []:
                    _record(str(ev_id), role_id, "judge", f"reason #{idx}", str(reason.get("text", "")))
        audit = sub.get("audit") or {}
        for idx, claim in enumerate(audit.get("claims") or [], start=1):
            if isinstance(claim, dict):
                for ev_id in claim.get("evidence_ids") or []:
                    _record(str(ev_id), role_id, "judge", f"audit.claim #{idx} ({claim.get('kind', '?')})", str(claim.get("text", "")))
        for alt in audit.get("alternatives") or []:
            if isinstance(alt, dict):
                for ev_id in alt.get("evidence_ids") or []:
                    _record(str(ev_id), role_id, "judge", f"audit.alternative ({alt.get('name', '?')})", str(alt.get("feasibility", "")))

    return citations


def inspect_run_contract_health(run_data: Dict[str, Any]) -> Dict[str, Any]:
    """Perform read-only structural and contract health checks for UI display."""
    issues: List[Dict[str, str]] = []
    valid, message = validate_result_input(run_data)
    if not valid:
        issues.append({"severity": "error", "path": "result", "message": message})
    required_top = (
        "run_id",
        "mode",
        "status",
        "case_id",
        "advocates",
        "judges",
        "validations",
        "error",
        "audit",
    )
    for key in required_top:
        if key not in run_data:
            issues.append({"severity": "error", "path": key, "message": f"Missing top-level key '{key}'."})

    status = run_data.get("status")
    if status not in ALLOWED_RUN_STATUSES:
        issues.append({"severity": "error", "path": "status", "message": f"Invalid status '{status}'."})

    exec_state = run_data.get("execution_state")
    if exec_state is not None and exec_state not in ALLOWED_EXECUTION_STATES:
        issues.append({"severity": "error", "path": "execution_state", "message": f"Invalid execution_state '{exec_state}'."})

    advocates = run_data.get("advocates") if isinstance(run_data.get("advocates"), dict) else {}
    judges = run_data.get("judges") if isinstance(run_data.get("judges"), dict) else {}
    validations = run_data.get("validations") if isinstance(run_data.get("validations"), dict) else {}

    failed_advocates = [
        rid for rid in ADVOCATE_ORDER
        if (rid in validations and not validations[rid].get("valid"))
        or (status == "completed" and rid not in advocates)
    ]
    if any(rid in validations and not validations[rid].get("valid") for rid in ADVOCATE_ORDER) and judges:
        issues.append(
            {
                "severity": "error",
                "path": "judges",
                "message": "Contract violation: judgments are present despite a failed advocate validation.",
            }
        )

    for rid, sub in advocates.items():
        if rid not in ADVOCATE_ORDER:
            issues.append({"severity": "error", "path": f"advocates.{rid}", "message": f"Unexpected advocate role '{rid}'."})
            continue
        if not isinstance(sub, dict):
            issues.append({"severity": "error", "path": f"advocates.{rid}", "message": "Submission must be an object."})
            continue
        args = sub.get("arguments") or []
        if len(args) != 3:
            issues.append({"severity": "error", "path": f"advocates.{rid}.arguments", "message": f"Expected 3 arguments, found {len(args)}."})
        closing_wc = word_count(str(sub.get("closing", "")))
        if closing_wc > 120:
            issues.append({"severity": "error", "path": f"advocates.{rid}.closing", "message": f"Closing exceeds 120 words ({closing_wc})."})
        for idx, arg in enumerate(args):
            for ev_id in (arg.get("evidence_ids") or []) if isinstance(arg, dict) else []:
                if ev_id not in VALID_EVIDENCE_IDS:
                    issues.append({"severity": "error", "path": f"advocates.{rid}.arguments[{idx}].evidence_ids", "message": f"Invalid evidence ID '{ev_id}'."})
        for idx, claim in enumerate((sub.get("audit") or {}).get("claims") or []):
            if isinstance(claim, dict):
                if claim.get("kind") == "FACT" and not (claim.get("evidence_ids") or []):
                    issues.append({"severity": "warning", "path": f"advocates.{rid}.audit.claims[{idx}]", "message": "FACT claim has no supporting evidence_ids."})
                for ev_id in claim.get("evidence_ids") or []:
                    if ev_id not in VALID_EVIDENCE_IDS:
                        issues.append({"severity": "error", "path": f"advocates.{rid}.audit.claims[{idx}].evidence_ids", "message": f"Invalid evidence ID '{ev_id}'."})

    for rid, sub in judges.items():
        if rid not in JUDGE_ORDER:
            issues.append({"severity": "error", "path": f"judges.{rid}", "message": f"Unexpected judge role '{rid}'."})
            continue
        if not isinstance(sub, dict):
            issues.append({"severity": "error", "path": f"judges.{rid}", "message": "Submission must be an object."})
            continue
        if not is_judgment_displayable(run_data, rid):
            issues.append({"severity": "error", "path": f"judges.{rid}", "message": "Judgment is present for a failed, blocked, or unvalidated judge."})
        verdict = sub.get("verdict")
        if verdict not in ALLOWED_VERDICTS:
            issues.append({"severity": "error", "path": f"judges.{rid}.verdict", "message": f"Invalid verdict '{verdict}'."})
        reasons = sub.get("reasons") or []
        if len(reasons) < 2:
            issues.append({"severity": "error", "path": f"judges.{rid}.reasons", "message": f"Expected >= 2 reasons, found {len(reasons)}."})
        for idx, reason in enumerate(reasons):
            for ev_id in (reason.get("evidence_ids") or []) if isinstance(reason, dict) else []:
                if ev_id not in VALID_EVIDENCE_IDS:
                    issues.append({"severity": "error", "path": f"judges.{rid}.reasons[{idx}].evidence_ids", "message": f"Invalid evidence ID '{ev_id}'."})

    not_run_roles = [
        rid for rid, val in validations.items()
        if isinstance(val, dict) and val.get("semantic_status") == "not_run"
    ]

    return {
        "issues": issues,
        "failed_advocates": failed_advocates,
        "not_run_semantic_roles": not_run_roles,
        "advocates_present": [r for r in ADVOCATE_ORDER if r in advocates],
        "judges_present": [r for r in JUDGE_ORDER if is_judgment_displayable(run_data, r)],
    }


def build_markdown_dossier(run_data: Dict[str, Any], pack: AssetPack, *, unverified: bool = False) -> str:
    """Generate a full Markdown report without merging judge verdicts."""
    lines: List[str] = []
    lines.append("# Tribunal Judicial Dossier")
    lines.append("")
    lines.append(f"- **Case ID:** `{run_data.get('case_id', 'TRB-JS-001')}`")
    lines.append(f"- **Run ID:** `{run_data.get('run_id', 'unknown')}`")
    lines.append(f"- **Mode:** `{run_data.get('mode', 'unknown')}`")
    lines.append(f"- **Run Status:** `{run_data.get('status', 'unknown')}`")
    if run_data.get("execution_state"):
        lines.append(f"- **Execution State:** `{run_data.get('execution_state')}`")
    audit_meta = run_data.get("audit") or {}
    if audit_meta.get("model"):
        lines.append(f"- **Model / Fixture Source:** `{audit_meta.get('model')}`")
    if audit_meta.get("version"):
        lines.append(f"- **Tribunal version:** `{audit_meta['version']}`")
        for role, model in audit_meta["participant_models"].items():
            lines.append(f"  - `{role}`: `{model}`")
        lines.append(f"- **Evaluator:** `{audit_meta.get('evaluator_model') or 'disabled'}`")
        usage = audit_meta.get("usage")
        if isinstance(usage, dict):
            lines.append(f"- **Requests:** {usage.get('requests')} · **Reported cost (USD):** {usage.get('cost_usd') if usage.get('cost_usd') is not None else 'unknown'}")
    if run_data.get("error"):
        lines.append(f"- **Run Notice / Error:** {run_data.get('error')}")
    lines.append("")
    if not unverified and (run_data.get("mode") == "mock" or audit_meta.get("model") == "offline-fixture"):
        lines.append("> **OFFLINE MOCK FIXTURE NOTICE:** This run was generated from deterministic offline mock fixtures for wiring verification only. These are NOT genuine model-generated arguments or judgments.")
        lines.append("")
    lines.append("> **Independence Notice:** The Tribunal produces separate judgments. Verdicts remain apart and are never merged into an aggregate outcome.")
    lines.append("")

    lines.append("## 1. Case Question & Agreed Facts (F11-F18)")
    lines.append("")
    if "Question" in pack.case_fields:
        lines.append(f"**Question:** {pack.case_fields['Question']}")
        lines.append("")
    for fid in VALID_EVIDENCE_IDS:
        if fid in pack.facts:
            lines.append(f"- **{fid}:** {pack.facts[fid]}")
    lines.append("")

    lines.append("## 2. Advocate Submissions")
    lines.append("")
    advocates = run_data.get("advocates") or {}
    validations = run_data.get("validations") or {}
    for rid in ADVOCATE_ORDER:
        prof = pack.advocate_profiles.get(rid)
        title = prof.display_name if prof else rid
        lines.append(f"### {title} (`{rid}`)")
        val = validations.get(rid)
        if isinstance(val, dict):
            lines.append(
                f"- Validation: `valid={val.get('valid')}`, `attempts={val.get('attempts')}`, `semantic_status={val.get('semantic_status')}`"
            )
        sub = advocates.get(rid)
        if not isinstance(sub, dict):
            lines.append("- *No submission available in this run.*")
            lines.append("")
            continue
        lines.append(f"- **Position:** {sub.get('position', '')}")
        lines.append("- **Arguments:**")
        for idx, arg in enumerate(sub.get("arguments") or [], start=1):
            eids = ", ".join(arg.get("evidence_ids") or [])
            lines.append(f"  {idx}. {arg.get('text', '')} *(Evidence: {eids})*")
        lines.append(f"- **Strongest Opposition:** {sub.get('strongest_opposition', '')}")
        lines.append(f"- **Response:** {sub.get('response', '')}")
        lines.append(f"- **Doubt:** {sub.get('doubt', '')}")
        closing = sub.get("closing", "")
        lines.append(f"- **Closing ({word_count(closing)} words):** {closing}")
        lines.extend(_analysis_lines(sub))
        lines.append("")

    lines.append("## 3. Independent Judge Reports")
    lines.append("")
    judges = run_data.get("judges") or {}
    for rid in JUDGE_ORDER:
        prof = pack.judge_profiles.get(rid)
        title = prof.display_name if prof else rid
        lines.append(f"### {title} (`{rid}`)")
        val = validations.get(rid)
        if isinstance(val, dict):
            lines.append(
                f"- Validation: `valid={val.get('valid')}`, `attempts={val.get('attempts')}`, `semantic_status={val.get('semantic_status')}`"
            )
        sub = judges.get(rid)
        if isinstance(sub, dict) and not is_judgment_displayable(run_data, rid):
            lines.append("- *Judgment withheld because the judge failed or was not validated.*")
            lines.append("")
            continue
        if not isinstance(sub, dict):
            lines.append("- *No judgment available in this run.*")
            lines.append("")
            continue
        lines.append(f"- **Verdict:** `{sub.get('verdict', '')}`")
        lines.append(f"- **Main Principle:** {sub.get('main_principle', '')}")
        lines.append("- **Reasons:**")
        for idx, r in enumerate(sub.get("reasons") or [], start=1):
            eids = ", ".join(r.get("evidence_ids") or [])
            lines.append(f"  {idx}. {r.get('text', '')} *(Evidence: {eids})*")
        lines.append(f"- **Strongest Objection:** {sub.get('strongest_objection', '')}")
        lines.append(f"- **Response:** {sub.get('response', '')}")
        lines.append(f"- **Doubt:** {sub.get('doubt', '')}")
        lines.extend(_analysis_lines(sub))
        lines.append("")

    lines.append("## 4. Validation Summary")
    lines.append("")
    if not validations:
        lines.append("*No validation records present in this run.*")
    else:
        for rid, val in validations.items():
            if not isinstance(val, dict):
                continue
            issues = val.get("issues") or []
            lines.append(
                f"- `{rid}`: valid=`{val.get('valid')}`, attempts=`{val.get('attempts')}`, semantic=`{val.get('semantic_status')}`, issues={len(issues)}"
            )
            for iss in issues:
                lines.append(f"  - [{iss.get('code')}] `{iss.get('path')}`: {iss.get('message')}")
    lines.append("")
    return "\n".join(lines)


def _analysis_lines(sub):
    audit = sub.get('audit', {})
    for key, answer in audit.get('question_answers', {}).items():
        yield f"#### Q{key.lstrip('Q')}\n{answer}\n"
    for row in audit.get('alternatives', []):
        yield f"#### {row['name']} ({', '.join(row['evidence_ids'])})"
        for field in ('feasibility', 'time_available', 'control_of_forces', 'failure_consequences'):
            yield f"- {field.replace('_', ' ').capitalize()}: {row[field]}"


def build_role_markdown_report(role_id: str, run_data: Dict[str, Any], pack: AssetPack, *, unverified: bool = False) -> str:
    """Build an individual Advocate or Judge Markdown report."""
    validations = run_data.get("validations") or {}
    val = validations.get(role_id) or {}
    is_mock = not unverified and (run_data.get("mode") == "mock" or (run_data.get("audit") or {}).get("model") == "offline-fixture")
    mock_note = "> **OFFLINE MOCK FIXTURE:** Deterministic test data only; not a genuine model-generated output.\n\n" if is_mock else ""
    audit = run_data.get("audit") or {}
    if audit.get("version"):
        mock_note += f"Version: `{audit['version']}` · Assigned model: `{audit['participant_models'][role_id]}`\n\n"
    if role_id in ADVOCATE_ORDER:
        prof = pack.advocate_profiles.get(role_id)
        sub = (run_data.get("advocates") or {}).get(role_id)
        header = prof.display_name if prof else role_id
        lines = [f"# Advocate Report: {header} (`{role_id}`)", ""]
        if mock_note:
            lines.append(mock_note.strip())
            lines.append("")
        lines.append(f"- **Run ID:** `{run_data.get('run_id', '')}` | **Status:** `{run_data.get('status', '')}`")
        if val:
            lines.append(f"- **Validation:** valid=`{val.get('valid')}`, attempts=`{val.get('attempts')}`, semantic=`{val.get('semantic_status')}`")
        lines.append("")
        if not isinstance(sub, dict):
            lines.append("*No submission recorded for this advocate.*")
            return "\n".join(lines)
        lines.append(f"## Position\n{sub.get('position', '')}\n")
        lines.append("## Arguments")
        for idx, arg in enumerate(sub.get("arguments") or [], start=1):
            lines.append(f"{idx}. {arg.get('text', '')} *(Evidence: {', '.join(arg.get('evidence_ids') or [])})*")
        lines.append(f"\n## Strongest Point Against You\n{sub.get('strongest_opposition', '')}\n")
        lines.append(f"## Response\n{sub.get('response', '')}\n")
        lines.append(f"## Doubt\n{sub.get('doubt', '')}\n")
        closing = sub.get("closing", "")
        lines.append(f"## Closing ({word_count(closing)} / 120 words)\n{closing}\n")
        lines.extend(_analysis_lines(sub))
        return "\n".join(lines)

    prof_j = pack.judge_profiles.get(role_id)
    sub_j = (run_data.get("judges") or {}).get(role_id)
    header_j = prof_j.display_name if prof_j else role_id
    lines = [f"# Independent Judge Report: {header_j} (`{role_id}`)", ""]
    if mock_note:
        lines.append(mock_note.strip())
        lines.append("")
    lines.append(f"- **Run ID:** `{run_data.get('run_id', '')}` | **Status:** `{run_data.get('status', '')}`")
    if val:
        lines.append(f"- **Validation:** valid=`{val.get('valid')}`, attempts=`{val.get('attempts')}`, semantic=`{val.get('semantic_status')}`")
    lines.append("")
    if isinstance(sub_j, dict) and not is_judgment_displayable(run_data, role_id):
        lines.append("*Judgment withheld because the judge failed or was not validated.*")
        return "\n".join(lines)
    if not isinstance(sub_j, dict):
        lines.append("*No judgment recorded for this judge.*")
        return "\n".join(lines)
    lines.append(f"## Verdict\n**{sub_j.get('verdict', '')}**\n")
    lines.append(f"## Main Principle\n{sub_j.get('main_principle', '')}\n")
    lines.append("## Reasons")
    for idx, r in enumerate(sub_j.get("reasons") or [], start=1):
        lines.append(f"{idx}. {r.get('text', '')} *(Evidence: {', '.join(r.get('evidence_ids') or [])})*")
    lines.append(f"\n## Strongest Objection\n{sub_j.get('strongest_objection', '')}\n")
    lines.append(f"## Response\n{sub_j.get('response', '')}\n")
    lines.append(f"## Doubt\n{sub_j.get('doubt', '')}\n")
    lines.extend(_analysis_lines(sub_j))
    return "\n".join(lines)


def build_validation_csv(run_data: Dict[str, Any]) -> str:
    """Export validation summary and issues as CSV."""
    buf = io.StringIO()
    csv_writer = csv.writer(buf)
    def write(row):
        csv_writer.writerow(["'" + v if isinstance(v, str) and v.lstrip().startswith(('=', '+', '-', '@'))
                             else v for v in row])
    write(["role_id", "valid", "attempts", "semantic_status", "issue_code", "issue_path", "issue_message"])
    validations = run_data.get("validations") or {}
    if not validations:
        write(["<none>", "", "", "", "EMPTY_RUN", "", str(run_data.get("error") or "No validations recorded")])
    for rid, val in validations.items():
        if not isinstance(val, dict):
            continue
        issues = val.get("issues") or []
        if not issues:
            write([rid, val.get("valid"), val.get("attempts"), val.get("semantic_status"), "", "", ""])
        else:
            for iss in issues:
                write(
                    [
                        rid,
                        val.get("valid"),
                        val.get("attempts"),
                        val.get("semantic_status"),
                        iss.get("code", ""),
                        iss.get("path", ""),
                        iss.get("message", ""),
                    ]
                )
    return buf.getvalue()
