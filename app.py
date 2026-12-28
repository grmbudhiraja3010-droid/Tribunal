"""Tribunal AI — Professional Judicial Streamlit Frontend."""

from __future__ import annotations

import json
import hmac
import os
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

import streamlit as st

from src.result_integrity import parse_json
from ui.asset_loader import load_asset_pack
from ui.data_service import (
    discover_run_files,
    get_charge_sheet_template,
    get_repo_root,
    is_backend_available,
    load_example_run,
    load_json_file,
    make_failed_run_payload,
    try_run_backend_tribunal,
    validate_charge_sheet_input,
    validate_result_input,
)
from ui.pages import (
    render_advocate_arguments,
    render_case_overview,
    render_download_reports,
    render_evidence_registry,
    render_execution_logs,
    render_judge_reports,
    render_validation_dashboard,
)
from ui.theme import get_judicial_css

PAGES = (
    "1. Case Overview",
    "2. Evidence Registry",
    "3. Four Individual Advocate Arguments",
    "4. Three Independent Judge Reports",
    "5. Validation Dashboard",
    "6. Execution Logs and Retry History",
    "7. Downloadable Reports",
)


def _init_session_state(repo_root: Path) -> None:
    if "run_data" not in st.session_state:
        st.session_state["run_data"] = load_example_run(repo_root)
        st.session_state["run_source_label"] = "contracts/example_run.json (Illustrative)"
    if "run_notice" not in st.session_state:
        st.session_state["run_notice"] = ""
    if "is_running_tribunal" not in st.session_state:
        st.session_state["is_running_tribunal"] = False
    if "charge_sheet_payload" not in st.session_state:
        st.session_state["charge_sheet_payload"] = None
    if "charge_sheet_valid" not in st.session_state:
        st.session_state["charge_sheet_valid"] = True
    if "charge_sheet_message" not in st.session_state:
        st.session_state["charge_sheet_message"] = "Bundled canonical TRB-JS-001 charge sheet ready."
    if "charge_sheet_source_label" not in st.session_state:
        st.session_state["charge_sheet_source_label"] = "Bundled TRB-JS-001"


def _render_run_mode_and_state_banner(run_data: Dict[str, Any]) -> None:
    run_id = str(run_data.get("run_id", ""))
    mode = str(run_data.get("mode", ""))
    status = str(run_data.get("status", ""))
    exec_state = str(run_data.get("execution_state") or "").upper()
    audit_meta = run_data.get("audit") or {}
    model_name = audit_meta.get("model")
    source = str(st.session_state.get("run_source_label", ""))
    inspected = source.startswith(("Inspected Result:", "Saved Run:"))

    if inspected:
        st.info("**UNVERIFIED RESULT FILE:** Its contents and claimed execution mode have not been authenticated.")
    if audit_meta.get("version"):
        label = "Version 1 · one shared model" if audit_meta["version"] == "v1" else "Version 2 · seven distinct models"
        st.caption(f"Displayed run: {label}" + (" · simulated routing" if mode == "mock" else ""))

    if run_id == "example-not-a-real-run":
        st.info(
            "**ILLUSTRATIVE SCHEMA EXAMPLE (`contracts/example_run.json`):** "
            "No agents were executed in this structural example. Select a Charge Sheet and click **Run Tribunal** to execute."
        )
    elif exec_state == "FAILED" or status == "failed":
        st.error(
            f"**EXECUTION FAILED (`mode='{mode}'`, `state='{exec_state or 'FAILED'}'`):** "
            f"{run_data.get('error') or 'Tribunal execution failed. No verdicts were produced.'}"
        )
    elif exec_state == "PARTIAL_FAILURE" or (status == "incomplete" and bool(run_data.get("judges"))):
        st.warning(
            f"**PARTIAL FAILURE (`mode='{mode}'`, `state='PARTIAL_FAILURE'`):** "
            f"{run_data.get('error') or 'One or more agents failed; remaining independent verdicts are preserved without defaults.'}"
        )
    elif status == "incomplete":
        st.warning(
            f"**INCOMPLETE RUN (`mode='{mode}'`, `state='{exec_state or 'INCOMPLETE'}'`):** "
            f"{run_data.get('error') or 'Execution did not complete all judgments.'}"
        )
    elif inspected:
        st.warning(f"**UNVERIFIED RESULT:** This file claims `{mode}` mode; its origin has not been authenticated.")
    elif mode == "mock" or model_name == "offline-fixture":
        st.warning(
            "**OFFLINE MOCK FIXTURE (`mode='mock'`, `model='offline-fixture'`):** "
            "Arguments and verdicts shown below are deterministic offline wiring fixtures, NOT genuine model-generated judgments."
        )
    elif mode == "live":
        st.success(
            f"**LIVE MODEL RUN COMPLETED (`mode='live'`, `model='{model_name or 'configured'}'`):** "
            "Results come from live model execution. Check Semantic Review badges before relying on outputs."
        )


def main() -> None:
    st.set_page_config(
        page_title="Tribunal AI — Case TRB-JS-001",
        page_icon="⚖️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(get_judicial_css(), unsafe_allow_html=True)

    repo_root = get_repo_root()
    hosted = os.getenv("TRIBUNAL_HOSTED") == "1"
    if hosted:
        secret = os.getenv("TRIBUNAL_ACCESS_CODE", "")
        if not secret:
            st.error("Hosted access is disabled. The administrator must configure an access code.")
            st.stop()
        if not st.session_state.get("access_granted"):
            with st.form("access"):
                code = st.text_input("Course access code", type="password")
                if st.form_submit_button("Enter Tribunal"):
                    if hmac.compare_digest(code.encode(), secret.encode()):
                        st.session_state["access_granted"] = True
                        st.rerun()
                    st.error("Invalid access code.")
            st.stop()
        if "private_run_root" not in st.session_state:
            st.session_state["private_run_root"] = Path(os.environ.get("RUNS_DIR", "runs")) / uuid.uuid4().hex
    try:
        pack = load_asset_pack(repo_root)
    except (OSError, ValueError):
        st.error("Case materials unavailable. See docs/architecture/ASSET_DISTRIBUTION.md for private setup.")
        st.stop()
    _init_session_state(repo_root)
    # Clear the previous page immediately, including while a new run is pending.
    output = st.empty()
    started = False

    with st.sidebar:
        st.markdown("## ⚖️ TRIBUNAL AI")
        st.caption(f"Case {pack.case_fields.get('Case ID', 'TRB-JS-001')} · Judicial Review")
        st.markdown("---")

        page = st.radio("Navigation", PAGES, index=0)

        st.markdown("---")
        st.markdown("### 1. Charge-Sheet Input")
        input_choice = st.radio(
            "Input Source",
            ["Bundled TRB-JS-001", "Upload Charge-Sheet JSON"],
            index=0,
        )

        staged_charge_sheet: Optional[Dict[str, Any]] = None
        cs_valid = True
        cs_msg = "Bundled canonical TRB-JS-001 charge sheet ready."
        cs_label = "Bundled TRB-JS-001"

        template_obj = get_charge_sheet_template()
        if template_obj is not None:
            st.download_button(
                label="Download Charge-Sheet Template (.json)",
                data=json.dumps(template_obj, indent=2, ensure_ascii=False),
                file_name="charge_sheet_template.json",
                mime="application/json",
                width="stretch",
            )

        if input_choice == "Upload Charge-Sheet JSON":
            cs_upload = st.file_uploader(
                "Submit `tribunal_charge_sheet` (.json)",
                type=["json"],
                key="charge_sheet_uploader",
            )
            if cs_upload is None:
                cs_valid = False
                cs_msg = "Upload a valid `tribunal_charge_sheet` JSON file before running."
                cs_label = "Awaiting Charge-Sheet Upload"
            else:
                cs_label = f"Uploaded: {cs_upload.name}"
                try:
                    raw_cs = json.loads(cs_upload.read().decode("utf-8"))
                    cs_valid, cs_msg, _ = validate_charge_sheet_input(raw_cs)
                    if cs_valid:
                        staged_charge_sheet = raw_cs
                except Exception as exc:
                    cs_valid = False
                    cs_msg = f"Invalid JSON syntax in charge sheet: {exc}"

        st.session_state["charge_sheet_payload"] = staged_charge_sheet
        st.session_state["charge_sheet_valid"] = cs_valid
        st.session_state["charge_sheet_message"] = cs_msg
        st.session_state["charge_sheet_source_label"] = cs_label

        if cs_valid:
            st.caption(f"Input Validated: {cs_label}")
        else:
            st.error(cs_msg)

        st.markdown("---")
        st.markdown("### 2. Run Tribunal")
        backend_ready = is_backend_available()
        exec_options = ["Backend Mock (Offline)"] if backend_ready else ["Backend Unavailable"]
        if backend_ready and (not hosted or os.getenv("TRIBUNAL_ALLOW_LIVE") == "1"):
            exec_options.append("Backend Live (OpenRouter)")

        version = st.selectbox("Tribunal version", ("v1", "v2"), format_func=lambda x:
                               "Version 1 · One shared model" if x == "v1" else "Version 2 · Seven distinct models",
                               key="tribunal_version")
        exec_mode = st.selectbox("Execution Mode", exec_options, index=0)
        semantic_toggle = False
        live_confirmed = True
        if backend_ready and exec_mode == "Backend Live (OpenRouter)":
            semantic_toggle = st.checkbox("Enable Semantic Review (Evaluator Model)", value=True)
            from src.config import Settings
            try:
                preview = Settings(mode="live", semantic_review=semantic_toggle, version=version)
                st.caption(f"Estimated spending limit: ${preview.max_cost_usd:.2f} · Up to {preview.max_api_attempts} requests. Provider billing may differ.")
                with st.expander("Model assignments"):
                    st.json(preview.participant_models)
                    if semantic_toggle:
                        st.text(f"Reviewer: {preview.evaluator_model}")
                live_confirmed = st.checkbox("Confirm live OpenRouter API execution", value=False,
                                             key=f"confirm_{version}_{semantic_toggle}")
            except (ValueError, OSError):
                st.error("Check OpenRouter configuration, model IDs and spending limits.")
                live_confirmed = False
                backend_ready = False
        else:
            st.caption("Offline fixtures simulate the selected version. No LLMs are called.")

        run_disabled = (
            bool(st.session_state.get("is_running_tribunal", False))
            or not backend_ready
            or not cs_valid
        )
        if st.button("Run Tribunal", width="stretch", disabled=run_disabled):
            if exec_mode == "Backend Live (OpenRouter)" and not live_confirmed:
                st.session_state["run_notice"] = (
                    "Live execution blocked: check 'Confirm live OpenRouter API execution' to prevent accidental API calls."
                )
            else:
                target_mode = "live" if "Live" in exec_mode else "mock"
                started = True
                st.session_state["is_running_tribunal"] = True
                st.session_state["run_data"] = make_failed_run_payload(
                    target_mode, "Execution interrupted before a result was returned."
                )
                st.session_state["run_source_label"] = f"Backend Run ({target_mode})"
                st.session_state["run_notice"] = ""
                try:
                    with st.spinner(f"Running Tribunal in {target_mode} mode..."):
                        result_data, msg = try_run_backend_tribunal(
                            mode=target_mode,
                            semantic_review=semantic_toggle,
                            repo_root=repo_root,
                            charge_sheet=staged_charge_sheet,
                            version=version,
                            runs_dir=st.session_state.get("private_run_root") if hosted else None,
                        )
                    st.session_state["run_data"] = result_data
                    st.session_state["run_source_label"] = f"Backend Run ({result_data.get('run_id', target_mode)})"
                    st.session_state["run_notice"] = msg
                except Exception:
                    failed_payload = make_failed_run_payload(target_mode, "Unexpected UI execution error.")
                    st.session_state["run_data"] = failed_payload
                    st.session_state["run_source_label"] = f"Failed Run ({target_mode})"
                    st.session_state["run_notice"] = failed_payload["error"]
                finally:
                    st.session_state["is_running_tribunal"] = False

        st.markdown("---")
        st.markdown("### 3. Inspect Stored Run (`result.json`)")
        st.caption("Inspection only — loading a saved result does not execute models or validate as a charge sheet.")
        excluded = []
        saved_runs = [] if hosted else discover_run_files(repo_root, finalized_only=True, excluded=excluded)
        if excluded:
            st.warning(f"{len(excluded)} run folder(s) excluded: incomplete, inconsistent or unreadable.")
        if saved_runs:
            run_choices = {f"{p.parent.name}/result.json": p for p in saved_runs}
            selected_name = st.selectbox("Saved runs/", list(run_choices.keys()))
            if st.button("Load Selected Run", width="stretch") and not started:
                try:
                    selected = load_json_file(run_choices[selected_name])
                    valid, message = validate_result_input(selected)
                    if not valid:
                        st.error(message)
                    else:
                        st.session_state["run_data"] = selected
                        st.session_state["run_source_label"] = f"Saved Run: {selected_name}"
                        st.session_state["run_notice"] = f"Loaded unverified stored run `{selected_name}`."
                except (OSError, ValueError):
                    st.error("Stored run is incomplete, inconsistent or unreadable. Active view unchanged.")
        elif hosted:
            st.caption("Server history is disabled. Inspect only a file you provide.")
        else:
            st.caption("No finalized runs available. Incomplete or inconsistent folders are excluded.")

        result_upload = st.file_uploader(
            "Inspect Stored `result.json`",
            type=["json"],
            key="result_file_uploader",
        )
        if st.button("Inspect Uploaded Result", width="stretch", disabled=result_upload is None) and not started:
            try:
                parsed = parse_json(result_upload.getvalue().decode("utf-8"))
                if isinstance(parsed, dict) and parsed.get("document_type") == "tribunal_charge_sheet":
                    st.error("This file is a `tribunal_charge_sheet` input, not a `result.json`. Submit it under Section 1 above.")
                else:
                    valid, message = validate_result_input(parsed)
                    if not valid:
                        st.error(message)
                    else:
                        st.session_state["run_data"] = parsed
                        st.session_state["run_source_label"] = f"Inspected Result: {result_upload.name}"
                        st.session_state["run_notice"] = f"Loaded unverified result `{result_upload.name}` for inspection."
            except (ValueError, RecursionError):
                st.error("Invalid result JSON or duplicate keys. Active view unchanged.")

        if st.button("Inspect Example Schema (`example_run.json`)", width="stretch") and not started:
            st.session_state["run_data"] = load_example_run(repo_root)
            st.session_state["run_source_label"] = "contracts/example_run.json (Illustrative)"
            st.session_state["run_notice"] = "Loaded structural illustration `contracts/example_run.json` (no agents executed)."

        valid_result, result_message = validate_result_input(st.session_state["run_data"])
        if not valid_result:
            bad = st.session_state["run_data"]
            mode = bad.get("mode") if isinstance(bad, dict) else "mock"
            st.session_state["run_data"] = make_failed_run_payload(mode, result_message)
            st.session_state["run_notice"] = result_message
        run_data = st.session_state["run_data"]
        st.markdown("---")
        st.caption(f"**Active View:** {st.session_state.get('run_source_label', '')}")
        st.caption(f"Run ID: `{run_data['run_id']}` · Mode: `{run_data['mode']}`")
        st.caption("Backend Status: " + ("Ready" if backend_ready else "Unavailable"))

    with output.container():
        if st.session_state.get("run_notice"):
            st.info(st.session_state["run_notice"])
        _render_run_mode_and_state_banner(run_data)
        renderers = (
            render_case_overview, render_evidence_registry, render_advocate_arguments,
            render_judge_reports, render_validation_dashboard, render_execution_logs,
            render_download_reports,
        )
        renderers[PAGES.index(page)](run_data, pack)


if __name__ == "__main__":
    main()
