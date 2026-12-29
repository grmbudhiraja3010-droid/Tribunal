"""P4/P5: active selection, imported consistency, and derived views."""
import asyncio
from copy import deepcopy
import json
from pathlib import Path
import sys
from unittest.mock import patch

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from src.config import Settings
from src.mock import MockProvider
from src.orchestrator import run_tribunal
from ui import data_service as ds
from ui.asset_loader import load_asset_pack


class RejectOne(MockProvider):
    def __init__(self, role):
        self.role = role

    async def generate(self, role, *args, **kwargs):
        if role == self.role:
            return {}
        return await super().generate(role, *args, **kwargs)


def execute(tmp_path, failed=None):
    settings = Settings(runs_dir=tmp_path / "runs")
    result = asyncio.run(run_tribunal(settings, RejectOne(failed)))
    return result.model_dump(mode="json")


def click(at, label):
    next(b for b in at.button if b.label == label).click().run()
    assert not at.exception


def navigate(at, page):
    nav = next(r for r in at.radio if r.label == "Navigation")
    # Preserve every original transition, including rerenders within the merged sections.
    sections = ["The case", "The case", "Arguments", "Judgments", "Evaluation and audit",
                "Evaluation and audit", "Evaluation and audit"]
    nav.set_value(sections[page - 1]).run()
    assert not at.exception


def upload(at, content):
    at.file_uploader(key="result_file_uploader").set_value(
        ("old.json", content, "application/json")
    ).run()
    assert not at.exception


@pytest.fixture
def app(tmp_path, monkeypatch):
    # Even the unmodified app must not discover or write the developer's runs.
    monkeypatch.setenv("RUNS_DIR", str(tmp_path / "runs"))
    monkeypatch.setattr(ds, "discover_run_files", lambda *args, **kwargs: [])
    return AppTest.from_file(str(Path("app.py").resolve()), default_timeout=20).run()


@pytest.mark.parametrize("failed,state,count", [
    (None, "COMPLETED", 3), ("jon_snow", "FAILED", 0), ("mill", "PARTIAL_FAILURE", 2),
])
def test_retained_upload_never_replaces_new_execution(app, tmp_path, failed, state, count):
    old = execute(tmp_path)
    upload(app, json.dumps(old).encode())
    navigate(app, 4)
    active = execute(tmp_path, failed)
    message = active["error"] or "New run completed"
    with patch.object(ds, "try_run_backend_tribunal", return_value=(active, message)) as wrapper:
        click(app, "Start New Tribunal")
        click(app, "Explore offline demonstration")
        assert wrapper.call_count == 1
        assert app.session_state["run_data"]["run_id"] == active["run_id"]
        assert app.session_state["run_data"]["execution_state"] == state
        navigate(app, 4)
        assert sum("VERDICT:" in m.value for m in app.markdown) == count
        for page in (1, 2, 3, 5, 6, 7, 4):
            navigate(app, page)
            assert app.session_state["run_notice"] == message
            assert active["run_id"] in app.session_state["run_source_label"]
            if state == "FAILED":
                assert any(message in e.value for e in app.error)
            if page == 7:
                preview = "\n".join(m.value for m in app.markdown)
                assert active["run_id"] in preview and old["run_id"] not in preview
                assert preview.count("**Verdict:**") == count
        app.run()
        assert app.session_state["run_data"] == active
        assert app.file_uploader(key="result_file_uploader").value is not None
        assert wrapper.call_count == 1


def test_inspection_requires_explicit_action_even_with_retained_file(app, tmp_path):
    old = execute(tmp_path)
    upload(app, json.dumps(old).encode())
    assert app.session_state["run_data"]["run_id"] != old["run_id"]
    click(app, "Inspect Uploaded Result")
    assert app.session_state["run_data"] == old
    failed = ds.make_failed_run_payload("mock", "storage failure", "fresh-failure")
    with patch.object(ds, "try_run_backend_tribunal", return_value=(failed, failed["error"])):
        click(app, "Explore offline demonstration")
    app.run()
    assert app.session_state["run_data"] == failed
    click(app, "Inspect Uploaded Result")
    assert app.session_state["run_data"] == old
    assert any("UNVERIFIED RESULT FILE" in m.value for m in app.info)
    assert any("Displayed run" in c.value and "Version 1" in c.value and "Offline demonstration" in c.value
               for c in app.caption)
    navigate(app, 7)
    assert any(old["run_id"] in m.value for m in app.markdown)


@pytest.mark.parametrize("content", [b"{", b'{"run_id":"a","run_id":"b"}'])
def test_bad_json_never_becomes_active(app, content):
    start = app.session_state["run_data"]
    upload(app, content)
    click(app, "Inspect Uploaded Result")
    assert app.error and app.session_state["run_data"] == start


@pytest.fixture(scope="module")
def complete(tmp_path_factory):
    return execute(tmp_path_factory.mktemp("integrity"))


@pytest.mark.parametrize("mutation", [
    lambda r: r["advocates"].pop("jon_snow"),
    lambda r: r.update(execution_state="RUNNING"),
    lambda r: r.update(execution_state="FAILED", status="incomplete"),
    lambda r: r.update(status="failed"),
    lambda r: r.update(error="failure"),
    lambda r: r.update(case_id="other"),
    lambda r: r.pop("case_id"),
    lambda r: r.pop("execution_state"),
    lambda r: r.pop("agent_states"),
    lambda r: r.pop("validations"),
    lambda r: r.update(run_id="../other"),
    lambda r: r.update(run_id=" "),
    lambda r: r.update(run_id="different-run"),
    lambda r: r["judges"].update(kant=r["judges"]["mill"]),
    lambda r: r["advocates"]["tyrion"].update(role_id="jon_snow"),
    lambda r: r["validations"]["kant"].update(role_id="arendt"),
    lambda r: r["validations"]["mill"].update(valid=False),
    lambda r: r["validations"]["mill"].update(valid="true"),
    lambda r: r["validations"]["kant"].pop("semantic_status"),
    lambda r: r["validations"]["kant"].update(semantic_status="error"),
    lambda r: r["validations"]["mill"].update(attempts=0),
    lambda r: r["agent_states"].update(kant="FAILED"),
    lambda r: r["agent_states"].pop("arendt"),
    lambda r: r["judges"].update(extra=r["judges"]["kant"]),
    lambda r: r["judges"]["mill"].update(verdict="MAYBE"),
    lambda r: r["judges"]["kant"]["reasons"][0].update(evidence_ids=["F99"]),
    lambda r: r["judges"]["kant"]["audit"]["claims"][0].update(evidence_ids=[]),
    lambda r: r["advocates"]["jon_snow"]["audit"]["alternatives"][0].update(evidence_ids=["F00"]),
])
def test_contradictory_import_is_rejected(complete, mutation):
    data = deepcopy(complete)
    mutation(data)
    assert not ds.validate_result_input(data)[0]
    assert ds.inspect_run_contract_health(data)["issues"]


def test_failed_judge_never_contributes_to_counts_citations_or_exports(tmp_path, complete):
    partial = execute(tmp_path, "mill")
    assert ds.validate_result_input(partial)[0]
    assert set(ds.result_for_display(partial)["judges"]) == {"kant", "arendt"}
    data = deepcopy(partial)
    data["judges"]["mill"] = deepcopy(complete["judges"]["mill"])
    data["judges"]["mill"]["main_principle"] = "WITHHELD_MARKER"
    assert ds.collect_evidence_citations(data) == ds.collect_evidence_citations(partial)
    assert ds.inspect_run_contract_health(data)["judges_present"] == ["kant", "arendt"]
    assert not ds.validate_result_input(data)[0]
    assert ds.result_for_display(data) == partial
    pack = load_asset_pack()
    assert "WITHHELD_MARKER" not in ds.build_markdown_dossier(data, pack)
    assert "WITHHELD_MARKER" not in ds.build_role_markdown_report("mill", data, pack)
    assert "mill" in data["judges"]


def test_bad_judge_reference_withheld_from_derived_views(complete):
    data = deepcopy(complete)
    data["judges"]["kant"]["audit"]["alternatives"][0]["evidence_ids"] = ["F99"]
    assert "kant" not in ds.result_for_display(data)["judges"]
    assert not ds.is_role_validated(data, "kant")
    assert not any(c["role_id"] == "kant" for refs in ds.collect_evidence_citations(data).values() for c in refs)


def test_partial_inspection_preserves_peer_judgments(app, tmp_path):
    partial = execute(tmp_path, "mill")
    upload(app, json.dumps(partial).encode())
    click(app, "Inspect Uploaded Result")
    navigate(app, 4)
    assert sum("VERDICT:" in m.value for m in app.markdown) == 2
    assert any("FAILED — NO VERDICT" in m.value for m in app.markdown)
    navigate(app, 1)
    assert next(m.value for m in app.metric if m.label == "Independent Judges") == "2 / 3"


@pytest.mark.parametrize("mutation", [
    lambda r: r["audit"].update(case_id="different"),
    lambda r: r["audit"].update(run_id="different"),
    lambda r: r["audit"].update(execution_state="RUNNING"),
    lambda r: r["audit"].update(evidence_hash="bad"),
    lambda r: r["audit"].update(judge_input_hash=None),
    lambda r: r["validations"]["mill"].update(semantic_status="passed"),  # mock
    lambda r: r["judges"]["kant"]["audit"].update(argument_references=["unknown"]),
    lambda r: r["judges"]["mill"]["audit"].update(question_answers={}),
    lambda r: r["judges"]["kant"]["reasons"].__setitem__(1, r["judges"]["kant"]["reasons"][0]),
    lambda r: r["advocates"]["jon_snow"].update(position="Changed without updating judge input"),
])
def test_modern_audit_consistency(complete, mutation):
    data = deepcopy(complete)
    mutation(data)
    assert not ds.validate_result_input(data)[0]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows open-reader replacement semantics")
def test_retained_upload_with_real_windows_failure_and_downloads(tmp_path, monkeypatch):
    monkeypatch.setenv("RUNS_DIR", str(tmp_path / "runs"))
    old = execute(tmp_path)
    at = AppTest.from_file(str(Path("app.py").resolve()), default_timeout=20).run()
    assert at.session_state["run_data"]["run_id"] == "example-not-a-real-run"
    upload(at, json.dumps(old).encode())
    click(at, "Inspect Uploaded Result")
    navigate(at, 4)
    original = Path.replace
    denied = []

    def hold_reader(source, target):
        if target.name == "manifest.json" and target.exists():
            with target.open("rb"):
                try:
                    return original(source, target)
                except PermissionError as exc:
                    denied.append(exc.winerror)
                    raise
        return original(source, target)

    with patch.object(Path, "replace", hold_reader):
        click(at, "Start New Tribunal")
        click(at, "Explore offline demonstration")
    assert 1 < len(denied) <= 6 and set(denied) <= {5, 32, 33}
    failed = at.session_state["run_data"]
    assert failed["execution_state"] == "FAILED"
    assert failed["run_id"] != old["run_id"]
    assert "storage" in failed["error"].lower() and "manifest.json" in failed["error"]
    navigate(at, 4)
    assert not any("VERDICT:" in m.value for m in at.markdown)
    with patch.object(st, "download_button", wraps=st.download_button) as buttons:
        navigate(at, 7)
    files = {call.kwargs["file_name"]: call.kwargs["data"] for call in buttons.call_args_list}
    assert all(failed["run_id"] in name for name in files)
    assert json.loads(files[f"tribunal_result_{failed['run_id']}.json"]) == failed
    assert all("**Verdict:**" not in text and "## Verdict" not in text for text in files.values())
    assert any(failed["error"] in e.value for e in at.error)
    click(at, "Load Selected Run")
    assert at.session_state["run_data"] == old
    assert at.session_state["run_source_label"].startswith("Saved Run:")
    # A new Streamlit session must not auto-open the remaining broken folder.
    (Path(old["audit"]["run_directory"]) / "kant.md").unlink()
    again = AppTest.from_file(str(Path("app.py").resolve()), default_timeout=20).run()
    assert not again.exception and not any(b.label == "Load Selected Run" for b in again.button)
    assert any("incomplete" in w.value.lower() for w in again.warning)
