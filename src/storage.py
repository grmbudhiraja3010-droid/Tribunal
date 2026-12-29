"""Atomic local writes and validation of finalized Tribunal run directories."""
from contextlib import suppress
import errno
import json
from pathlib import Path
import tempfile
import time

from .evidence import ADVOCATES, JUDGES, digest
from .result_integrity import check_result, parse_json
from .schemas import Advocate, Judge
from .validators import normalize_admissions
from .repair import reconstruct, repair_path


class StorageError(OSError):
    """A local artifact failed; generation must never be retried for this."""

    def __init__(self, path, cause, stage="write"):
        code = getattr(cause, "winerror", None) or getattr(cause, "errno", None)
        detail = f"OS code {code}" if code else "inconsistent or unreadable artifact"
        super().__init__(f"Storage failure at {path.name} ({stage}, {detail}). Run not finalized.")
        self.run_id = None


def write_text(path, text):
    """One writer per run. Only retry replacement, with the file already closed."""
    temp = None
    stage = "temporary write"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.",
            suffix=".tmp", delete=False,
        ) as stream:
            temp = Path(stream.name)
            stream.write(text)
        stage = "replace"
        for delay in (0.01, 0.02, 0.04, 0.08, None):
            try:
                temp.replace(path)
                temp = None
                return
            except OSError as exc:
                # Windows can report access denied for a reader denying delete sharing.
                transient = getattr(exc, "winerror", None) in (5, 32, 33) or exc.errno == errno.EBUSY
                if delay is None or not transient:
                    raise
                time.sleep(delay)
    except OSError as exc:
        raise StorageError(path, exc, stage) from exc
    finally:
        if temp is not None:
            with suppress(OSError):
                temp.unlink()


def save(path, value):
    write_text(path, json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n")


def judgment_report(mode, role, judgment):
    label = "offline fixture" if mode == "mock" else "independent judgment"
    reasons = "\n".join(f'- {p.text} ({", ".join(p.evidence_ids)})' for p in judgment.reasons)
    return (
        f"# {role} — {label}\n\nVerdict: {judgment.verdict}\n\n"
        f"Main principle: {judgment.main_principle}\n\nReasons:\n{reasons}\n\n"
        f"Strongest objection: {judgment.strongest_objection}\n\n"
        f"Response: {judgment.response}\n\nDoubt: {judgment.doubt}\n"
    )


def read_json(path):
    return parse_json(path.read_text(encoding="utf-8"))


def verify_artifacts(directory, data):
    """Check the same completion condition before publication and again on reopen."""
    check_result(data)
    if directory.name != data["run_id"] or data["execution_state"] not in (
        "COMPLETED", "PARTIAL_FAILURE", "FAILED"
    ):
        raise ValueError("Directory and final result disagree")
    manifest = read_json(directory / "manifest.json")
    if manifest != {k: data[k] for k in ("run_id", "mode", "execution_state", "agent_states", "audit")}:
        raise ValueError("Manifest and result disagree")
    audit = data["audit"]
    case = read_json(directory / "evidence_snapshot.json")
    if digest(case) != audit["evidence_hash"]:
        raise ValueError("Evidence snapshot mismatch")
    advocates = data["advocates"]
    records = data["validations"]
    if read_json(directory / "advocate_checkpoint.json") != {
        "evidence_hash": audit["evidence_hash"], "advocates": advocates,
        "validations": {r: records[r] for r in ADVOCATES},
    }:
        raise ValueError("Advocate checkpoint mismatch")
    judge_hash = None
    if len(advocates) == len(ADVOCATES):
        judge_hash = digest({"case": case, "arguments": [advocates[r] for r in ADVOCATES]})
    if audit["judge_input_hash"] != judge_hash or set(audit["prompt_hashes"]) != set(records):
        raise ValueError("Run input hashes disagree")

    for role, record in records.items():
        folder = directory / "attempts" / role
        for n in range(1, record["attempts"] + 1):
            validation = read_json(folder / f"{n}.validation.json")
            raw_path = folder / f"{n}.json"
            raw = read_json(raw_path) if raw_path.exists() else None
            if raw is None:
                # No response file is expected only for a documented provider failure.
                allowed = {"malformed_model_output", "authentication_error", "transport_error",
                           "request_budget_exhausted", "execution_error", "provider_request_rejected",
                           "provider_credit_error", "provider_permission_error", "provider_error"}
                if not validation["issues"] or any(i["code"] not in allowed for i in validation["issues"]):
                    raise ValueError("Missing recorded attempt")
            elif "response" not in raw or not isinstance(raw["request_hash"], str):
                raise ValueError("Malformed attempt")
            elif "patch" in raw:
                if n == 1 or raw.get("base_attempt") != n - 1 or not isinstance(raw["patch"], dict):
                    raise ValueError("Invalid repair reference")
                prior = read_json(folder / f"{n - 1}.json")["response"]
                if not isinstance(prior, dict) or raw.get('patch_format') not in (None, 'nested'):
                    raise ValueError("Invalid repair format")
                targets = raw.get('target_paths')
                if 'target_paths' in raw:
                    issues = read_json(folder / f"{n - 1}.validation.json")['issues']
                    if raw.get('patch_format') != 'nested' or not targets or targets != [
                            repair_path(prior, i['path'], i['message']) for i in issues]:
                        raise ValueError("Repair scope mismatch")
                rebuilt = (reconstruct(prior, raw["patch"], targets) if raw.get('patch_format') == 'nested'
                           else {**prior, **raw["patch"]})
                if rebuilt != raw["response"]:
                    raise ValueError("Repair reconstruction mismatch")
            if n < record["attempts"] and not validation["issues"]:
                raise ValueError("Unexpected retry after success")
            if n == 1 and raw is not None and raw["request_hash"] != audit["prompt_hashes"][role]:
                raise ValueError("Initial request hash mismatch")
        if validation != {k: record[k] for k in ("semantic_status", "issues")}:
            raise ValueError("Final validation mismatch")
        if record["valid"]:
            model = Advocate if role in ADVOCATES else Judge
            output = model.model_validate(normalize_admissions(role, raw["response"])).model_dump(mode="json")
            if output != (advocates if role in ADVOCATES else data["judges"])[role]:
                raise ValueError("Accepted submission mismatch")
    for role in JUDGES:
        report = directory / f"{role}.md"
        if role in data["judges"]:
            judgment = Judge.model_validate(data["judges"][role])
            if report.read_text(encoding="utf-8") != judgment_report(data["mode"], role, judgment):
                raise ValueError("Judgment report mismatch")
        elif report.exists():
            raise ValueError("Unexpected judgment report")


def load_stored_result(path):
    """Never follow a directory supplied by the JSON itself."""
    try:
        if path.name != "result.json":
            raise ValueError("Expected the published result")
        data = read_json(path)
        verify_artifacts(path.parent, data)
        return data
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        raise ValueError("Stored run is incomplete, unreadable or inconsistent.") from exc
