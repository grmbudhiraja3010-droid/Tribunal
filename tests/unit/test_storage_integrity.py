"""P6: controlled replacement failures, publication order and reopening."""
import asyncio
import errno
import json
import sys
from pathlib import Path

import pytest

import main
from src.config import Settings
from src.mock import MockProvider
from src.orchestrator import run_tribunal, save
from ui.data_service import discover_run_files, try_run_backend_tribunal


class Counter(MockProvider):
    def __init__(self):
        self.calls = []

    async def generate(self, role, *args, **kwargs):
        self.calls.append(role)
        return await super().generate(role, *args, **kwargs)


def replace_fault(monkeypatch, target, failures, *, final_only=False, code=errno.EBUSY):
    original = Path.replace
    hits = []

    def replace(source, dest):
        if Path(dest).name == target and (
            not final_only or json.loads(source.read_text("utf8"))["execution_state"] == "COMPLETED"
        ):
            hits.append(source)
            if len(hits) <= failures:
                raise OSError(code, "controlled storage error")
        return original(source, dest)

    monkeypatch.setattr(Path, "replace", replace)
    return hits


def test_unique_sibling_temps_preserve_last_file(tmp_path, monkeypatch):
    dest = tmp_path / "manifest.json"
    save(dest, {"sequence": 1})
    attempts = replace_fault(monkeypatch, dest.name, 100, code=errno.ENOSPC)
    for n in (2, 3):
        with pytest.raises(OSError):
            save(dest, {"sequence": n})
    assert len(attempts) == 2  # no retries on disk-full
    assert len(set(attempts)) == 2
    assert all(p.parent == tmp_path and not p.exists() for p in attempts)
    assert json.loads(dest.read_text()) == {"sequence": 1}


def test_transient_final_lock_retries_only_storage(tmp_path, monkeypatch):
    hits = replace_fault(monkeypatch, "manifest.json", 2, final_only=True)
    provider = Counter()
    result = asyncio.run(run_tribunal(Settings(runs_dir=tmp_path / "runs"), provider))
    assert result.execution_state == "COMPLETED"
    assert len(hits) == 3 and len(provider.calls) == len(set(provider.calls)) == 7
    assert discover_run_files(tmp_path) == [Path(result.audit["run_directory"]) / "result.json"]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows open-reader replacement semantics")
@pytest.mark.parametrize("release", [True, False])
def test_real_windows_reader_lock(tmp_path, monkeypatch, release):
    dest = tmp_path / "manifest.json"
    save(dest, {"n": 1})
    original = Path.replace
    failed = []
    with dest.open("rb") as reader:
        def replace(source, target):
            try:
                return original(source, target)
            except PermissionError as exc:
                failed.append(exc.winerror)
                if release:
                    reader.close()
                raise

        monkeypatch.setattr(Path, "replace", replace)
        if release:
            save(dest, {"n": 2})
            assert json.loads(dest.read_text())["n"] == 2
        else:
            with pytest.raises(OSError):
                save(dest, {"n": 2})
            assert json.loads(dest.read_text())["n"] == 1
            assert 1 < len(failed) <= 6
        assert failed and set(failed) <= {5, 32, 33}
    assert list(tmp_path.iterdir()) == [dest]


@pytest.mark.parametrize("target", ["manifest.json", "result.json", "mill.md", "1.validation.json"])
def test_persistent_storage_failure_is_distinct_and_never_publishes(tmp_path, monkeypatch, target):
    hits = replace_fault(monkeypatch, target, 100, final_only=target == "manifest.json")
    provider = Counter()
    result, notice = try_run_backend_tribunal(repo_root=tmp_path, provider=provider)
    folder, = (tmp_path / "runs").iterdir()
    assert result["execution_state"] == "FAILED" and not result["judges"]
    assert "storage" in notice.lower() and target in notice
    assert result["run_id"] == folder.name
    assert 1 < len(hits) <= 6
    assert len(provider.calls) == len(set(provider.calls))
    assert not discover_run_files(tmp_path)
    assert not list(folder.rglob("*.tmp"))
    assert json.loads((folder / "manifest.json").read_text("utf8"))["execution_state"] != "COMPLETED"
    if target != "1.validation.json":
        assert len(provider.calls) == 7
        assert len(list(folder.glob("attempts/*/1.json"))) == 7
        assert (folder / "advocate_checkpoint.json").is_file()


def test_cli_failure_is_nonzero_and_explicit(tmp_path, monkeypatch, capsys):
    replace_fault(monkeypatch, "manifest.json", 100, final_only=True)
    monkeypatch.setattr(main.Settings, "from_env", lambda *args: Settings(runs_dir=tmp_path / "runs"))
    monkeypatch.setattr(sys, "argv", ["main.py", "--mode", "mock"])
    assert main.main() != 0
    captured = capsys.readouterr()
    assert "storage" in captured.err.lower() and "completed:" not in captured.out
    assert not discover_run_files(tmp_path)


@pytest.mark.parametrize("damage", [
    "manifest-state", "manifest-id", "manifest-role", "result-status", "result-id",
    "missing-manifest", "missing-report", "wrong-report", "missing-checkpoint",
    "missing-snapshot", "missing-attempt", "missing-validation", "corrupt-result",
])
def test_interrupted_or_inconsistent_run_is_not_discoverable(tmp_path, damage):
    result = asyncio.run(run_tribunal(Settings(runs_dir=tmp_path / "runs")))
    d = Path(result.audit["run_directory"])
    assert discover_run_files(tmp_path) == [d / "result.json"]
    missing = {
        "missing-manifest": "manifest.json", "missing-report": "kant.md",
        "missing-checkpoint": "advocate_checkpoint.json", "missing-snapshot": "evidence_snapshot.json",
        "missing-attempt": "attempts/mill/1.json", "missing-validation": "attempts/kant/1.validation.json",
    }
    if damage in missing:
        (d / missing[damage]).unlink()
    elif damage == "corrupt-result":
        (d / "result.json").write_text("{")
    elif damage == "wrong-report":
        (d / "kant.md").write_bytes((d / "mill.md").read_bytes())
    else:
        kind, field = damage.split("-")
        path = d / f"{kind}.json"
        value = json.loads(path.read_text("utf8"))
        if field == "role":
            value["agent_states"]["kant"] = "FAILED"
        else:
            key, replacement = {"state": ("execution_state", "RUNNING"),
                                "status": ("status", "failed"), "id": ("run_id", "other")}[field]
            value[key] = replacement
        save(path, value)
    assert not discover_run_files(tmp_path)


@pytest.mark.parametrize("target", ["evidence_snapshot.json", "manifest.json", "1.json", "advocate_checkpoint.json"])
def test_early_storage_failure_aborts_without_replaying(tmp_path, monkeypatch, target):
    hits = replace_fault(monkeypatch, target, 100, code=errno.ENOSPC)
    provider = Counter()
    result, notice = try_run_backend_tribunal(repo_root=tmp_path, provider=provider)
    assert result["execution_state"] == "FAILED" and not result["judges"]
    assert "storage" in notice.lower() and target in notice and str(errno.ENOSPC) in notice
    assert len(hits) == 1 and len(provider.calls) == len(set(provider.calls)) <= 4
    assert not discover_run_files(tmp_path)


def test_cli_read_only_reopen_requires_final_artifacts(tmp_path, monkeypatch, capsys):
    result = asyncio.run(run_tribunal(Settings(runs_dir=tmp_path / "runs")))
    folder = Path(result.audit["run_directory"])
    monkeypatch.setattr(sys, "argv", ["main.py", "--inspect-run", str(folder)])
    monkeypatch.setattr(main, "run_tribunal", lambda *_: pytest.fail("inspection replayed generation"))
    assert main.main() == 0
    assert "COMPLETED" in capsys.readouterr().out
    (folder / "result.json").unlink()
    assert main.main() != 0
    assert "incomplete" in capsys.readouterr().err.lower()


def test_failed_attempt_cannot_disappear_from_partial_run(tmp_path):
    class RejectMill(MockProvider):
        async def generate(self, role, *args, **kwargs):
            return {} if role == "mill" else await super().generate(role, *args, **kwargs)

    result = asyncio.run(run_tribunal(Settings(runs_dir=tmp_path / "runs"), RejectMill()))
    folder = Path(result.audit["run_directory"])
    assert result.execution_state == "PARTIAL_FAILURE"
    assert discover_run_files(tmp_path) == [folder / "result.json"]
    assert {p.name for p in folder.glob("*.md")} == {"kant.md", "arendt.md"}
    (folder / "attempts/mill/1.json").unlink()
    assert not discover_run_files(tmp_path)
