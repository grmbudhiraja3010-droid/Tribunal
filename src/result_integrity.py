"""Cross-field checks shared by result inspection and local run recovery."""
import json
import re
from pathlib import PureWindowsPath

from .evidence import ADVOCATES, JUDGES, accept_charge_sheet, digest
from .schemas import Advocate, Judge, RunResult
from .validators import validate
from .routing import validate_panel

ROLES = ADVOCATES + JUDGES
FACT_IDS = frozenset(f"F{n}" for n in range(11, 19))


def _unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("Duplicate JSON key")
        obj[key] = value
    return obj


def parse_json(text):
    return json.loads(text, object_pairs_hook=_unique_keys)


def _references_ok(submission, points):
    audit = submission.get("audit")
    if not isinstance(audit, dict):
        return False
    groups = (submission.get(points), audit.get("claims"), audit.get("alternatives"))
    for group in groups:
        if not isinstance(group, list):
            return False
        for item in group:
            if not isinstance(item, dict):
                return False
            refs = item.get("evidence_ids")
            if not isinstance(refs, list) or any(not isinstance(x, str) or x not in FACT_IDS for x in refs):
                return False
            if not refs and item.get("kind") not in ("NORMATIVE", "PROFILE_CONCESSION"):
                return False
    return True


def eligible(data, role):
    """Check a single role, including the four prerequisites for a ruling."""
    if role not in ROLES:
        return False
    judge = role in JUDGES
    submissions = data.get("judges" if judge else "advocates") or {}
    validations = data.get("validations") or {}
    states = data.get("agent_states") or {}
    if not all(isinstance(x, dict) for x in (submissions, validations, states)):
        return False
    output, record = submissions.get(role), validations.get(role)
    if not isinstance(output, dict) or not isinstance(record, dict):
        return False
    if (data.get("case_id") != "TRB-JS-001"
            or output.get("role_id") != role or record.get("role_id") != role
            or record.get("valid") is not True or record.get("issues") != []
            or type(record.get("attempts")) is not int or record["attempts"] not in (1, 2, 3)
            or record.get("semantic_status") not in ("passed", "not_run")
            or states.get(role, "COMPLETED") != "COMPLETED"
            or not _references_ok(output, "reasons" if judge else "arguments")):
        return False
    try:
        (Judge if judge else Advocate).model_validate(output)
    except ValueError:
        return False
    audit = data.get("audit")
    if isinstance(audit, dict) and audit.get("run_directory") is not None:
        if states.get(role) != "COMPLETED":
            return False
        if data.get("mode") == "mock" and record["semantic_status"] != "not_run":
            return False
        if judge and validate(role, output, FACT_IDS)[1]:
            return False
    if not judge:
        return True
    state = data.get("execution_state")
    status = data.get("status")
    if state is None:  # Older standalone files only have lowercase status.
        state = "COMPLETED" if status == "completed" else "PARTIAL_FAILURE"
    return (
        (state, status) in (("COMPLETED", "completed"), ("PARTIAL_FAILURE", "incomplete"))
        and output.get("verdict") in ("JUSTIFIED", "NOT JUSTIFIED")
        and len(output["reasons"]) >= 2
        and all(eligible(data, advocate) for advocate in ADVOCATES)
    )


def _check_inputs(result):
    """Compare the claimed backend inputs with the canonical case and submitted panel."""
    try:
        case = accept_charge_sheet()
    except OSError as exc:
        raise ValueError("Case unavailable for input verification") from exc
    expected = None
    if len(result.advocates) == len(ADVOCATES):
        arguments = [result.advocates[r].model_dump(mode="json") for r in ADVOCATES]
        expected = digest({"case": case, "arguments": arguments})
    if result.audit.get("evidence_hash") != digest(case) or result.audit.get("judge_input_hash") != expected:
        raise ValueError("Case or judge input mismatch")
    hashes = result.audit.get("prompt_hashes")
    if (not isinstance(hashes, dict) or set(hashes) != set(result.validations)
            or any(not isinstance(h, str) or not re.fullmatch(r"[a-f0-9]{64}", h) for h in hashes.values())):
        raise ValueError("Invalid prompt hash inventory")


def check_result(data):
    """Raise ValueError for inconsistent data. A valid file is still untrusted."""
    if not isinstance(data, dict) or "case_id" not in data:
        raise ValueError("Missing case identifier")
    # Strict JSON mode accepts string enum literals without coercing flags or counts.
    result = RunResult.model_validate_json(json.dumps(data, allow_nan=False), strict=True)
    if 'version' in result.audit or 'participant_models' in result.audit:
        models = result.audit.get('participant_models')
        version = result.audit.get('version')
        validate_panel(version, models)
        expected = 'offline-fixture' if result.mode == 'mock' else (
            models[ADVOCATES[0]] if version == 'v1' else 'per-participant')
        if result.audit.get('model') != expected:
            raise ValueError('Model assignment and version disagree')
        if result.audit.get('evaluator_model') and any(
                v.valid and v.semantic_status != 'passed' for v in result.validations.values()):
            raise ValueError('Missing requested semantic review')
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", data["run_id"]):
        raise ValueError("Invalid run identifier")
    for field in ("run_id", "case_id", "mode", "status", "execution_state", "agent_states"):
        if field in result.audit and result.audit[field] != data.get(field):
            raise ValueError("Conflicting run metadata")
    directory = result.audit.get("run_directory")
    if "run_directory" in result.audit or "prompt_hashes" in result.audit:
        if not isinstance(directory, str) or PureWindowsPath(directory).name != result.run_id:
            raise ValueError("Run identifier and directory disagree")
        if not {"execution_state", "agent_states"} <= data.keys():
            raise ValueError("Missing run lifecycle")
        if (result.mode == "mock") != (result.audit.get("model") == "offline-fixture"):
            raise ValueError("Inconsistent fixture mode")

    states = result.agent_states
    records = result.validations
    outputs = {**result.advocates, **result.judges}
    if (set(result.advocates) - set(ADVOCATES) or set(result.judges) - set(JUDGES)
            or set(records) - set(ROLES) or ("agent_states" in data and set(states) != set(ROLES))):
        raise ValueError("Unexpected or missing role identities")
    state = data.get("execution_state")
    if state is None:
        if states:
            raise ValueError("Missing execution state")
        state = {"completed": "COMPLETED", "incomplete": "PARTIAL_FAILURE", "failed": "FAILED"}[result.status]
    if state in ("PENDING", "RUNNING"):
        if (result.status != "incomplete" or outputs or records
                or (state == "PENDING" and "RUNNING" in states.values())
                or any(s not in ("PENDING", "RUNNING") for s in states.values())):
            raise ValueError("Unfinished run contains final data")
        return
    if result.run_id == "example-not-a-real-run":
        raise ValueError("An example cannot be an execution")
    if state == "COMPLETED":
        if result.status != "completed" or result.error is not None or len(result.judges) != 3:
            raise ValueError("Contradictory completion indicators")
    elif state == "PARTIAL_FAILURE":
        if result.status != "incomplete" or not result.error or len(result.judges) not in (1, 2):
            raise ValueError("Invalid partial execution")
    else:
        if result.status not in ("failed", "incomplete") or not result.error or result.judges:
            raise ValueError("Invalid failed execution")
        # The UI can fail before generation or lose storage. There are no role results.
        if not records and not outputs and result.status == "failed" and directory is None:
            if any(s not in ("FAILED", "SKIPPED") for s in states.values()):
                raise ValueError("Failed wrapper claims completed roles")
            return

    full_panel = set(result.advocates) == set(ADVOCATES)
    expected = set(ROLES if full_panel else ADVOCATES)
    if set(records) != expected or set(outputs) - expected:
        raise ValueError("Missing role evidence or blocked judge")
    for role in ROLES:
        record = records.get(role)
        if record is None:
            expected_state = "SKIPPED"
        else:
            if record.role_id != role or record.attempts < 1 or record.valid != (role in outputs):
                raise ValueError("Validation and submission disagree")
            if record.valid and not eligible(data, role):
                raise ValueError("Invalid role, validation, verdict or evidence reference")
            if not record.valid and (not record.issues or record.semantic_status == "passed"):
                raise ValueError("Contradictory failed validation")
            expected_state = "COMPLETED" if record.valid else "FAILED"
        if states and states[role] != expected_state:
            raise ValueError("Role state and validation disagree")
    if directory is not None:
        _check_inputs(result)
