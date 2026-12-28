"""Page 6: Execution Logs and Retry History."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List

import streamlit as st

from ui.asset_loader import ADVOCATE_ORDER, JUDGE_ORDER, AssetPack
from ui.data_service import discover_run_audit_artifacts, is_judgment_displayable, result_for_display
from ui.theme import render_judicial_table_html, safe_text, status_badge_html


def render_execution_logs(run_data: Dict[str, Any], pack: AssetPack) -> None:
    st.markdown(
        """
        <div class="tribunal-banner">
            <div class="tribunal-banner-kicker">AUDIT TRAIL &amp; RETRY TELEMETRY</div>
            <div class="tribunal-banner-title" role="heading" aria-level="1">Execution Logs &amp; Retry History</div>
            <div class="tribunal-banner-sub">Inspect run hashes, token usage metadata, retry counts per role, and on-disk audit artifacts.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    run_id = str(run_data.get("run_id", "unknown"))
    audit = run_data.get("audit") or {}
    exec_state = run_data.get("execution_state") or "—"
    agent_states = run_data.get("agent_states") or {}

    c1, c2, c3 = st.columns(3)
    c1.markdown(
        f"""
        <div class="judicial-card">
            <div class="judicial-label">Run Identifier &amp; Timing</div>
            <code>{safe_text(run_id)}</code><br/>
            <span style="font-size:0.85rem;">
                Mode: <strong>{safe_text(run_data.get("mode", ""))}</strong> | Status: <strong>{safe_text(run_data.get("status", ""))}</strong> | State: <strong>{safe_text(exec_state)}</strong><br/>
                Model: <code>{safe_text(audit.get("model") or "n/a")}</code><br/>
                Elapsed: <code>{safe_text(audit.get("elapsed_seconds") if audit.get("elapsed_seconds") is not None else "n/a")}s</code>
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c2.markdown(
        f"""
        <div class="judicial-card">
            <div class="judicial-label">Cryptographic Input Hashes</div>
            <div style="font-size:0.85rem;">
                <strong>evidence_hash:</strong> <code>{safe_text(audit.get("evidence_hash") or "null")}</code><br/>
                <strong>judge_input_hash:</strong> <code>{safe_text(audit.get("judge_input_hash") or "null")}</code>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c3.markdown(
        f"""
        <div class="judicial-card">
            <div class="judicial-label">Usage &amp; Output Directory</div>
            <div style="font-size:0.85rem;">
                <strong>usage:</strong> <code>{safe_text(json.dumps({k: v for k, v in audit["usage"].items() if k != "calls"}) if isinstance(audit.get("usage"), dict) else "unknown")}</code><br/>
                <strong>dir:</strong> <code>{safe_text(audit.get("run_directory") or "n/a")}</code>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if audit.get("version"):
        st.subheader("Assigned participant models")
        st.table([{"Role": role, "Model": model} for role, model in audit["participant_models"].items()])
        st.text(f"Evaluator: {audit.get('evaluator_model') or 'disabled'}")
        if isinstance(audit.get("usage"), dict):
            with st.expander("Provider requests, returned models and charges"):
                st.json(audit["usage"].get("calls", []))
    if audit.get("prompt_hashes"):
        with st.expander("Prompt Hashes by Role"):
            st.json(audit["prompt_hashes"])

    if run_data.get("error"):
        st.error(f"Recorded Run Error / Notice: {run_data.get('error')}")

    st.subheader("Role Execution & Retry History (Max 3 Attempts)")
    validations = run_data.get("validations") or {}
    retry_rows: List[List[Any]] = []
    for rid in list(ADVOCATE_ORDER) + list(JUDGE_ORDER):
        val = validations.get(rid)
        ag_state = str(agent_states.get(rid, "—"))
        if not isinstance(val, dict):
            retry_rows.append(
                [rid, ag_state, "0 / 3", "No", "UNEVALUATED (not_run)", "Not executed / absent", 0]
            )
            continue
        attempts = int(val.get("attempts", 0))
        valid = bool(val.get("valid"))
        if valid and attempts == 1:
            outcome = "Passed on first attempt"
        elif valid and attempts > 1:
            outcome = f"Recovered after {attempts - 1} retry(ies)"
        elif not valid and attempts >= 3:
            outcome = "Retry budget exhausted (3/3)"
        elif not valid and attempts == 0:
            outcome = "Skipped / halted before execution"
        else:
            outcome = f"Failed after {attempts} attempt(s)"
        sem_raw = str(val.get("semantic_status", "not_run"))
        sem_disp = "UNEVALUATED (not_run)" if sem_raw == "not_run" else sem_raw.upper()
        retry_rows.append(
            [
                rid,
                ag_state,
                f"{attempts} / 3",
                "Yes" if valid else "No",
                sem_disp,
                outcome,
                len(val.get("issues") or []),
            ]
        )

    st.markdown(
        render_judicial_table_html(
            ["Role ID", "Agent State", "Attempts", "Final Valid", "Semantic Status", "Outcome", "Issues"],
            retry_rows,
        ),
        unsafe_allow_html=True,
    )

    for rid, val in validations.items():
        if isinstance(val, dict) and (val.get("issues") or int(val.get("attempts", 0)) > 1 or not val.get("valid")):
            variant = "valid" if val.get("valid") else "fail"
            badge = status_badge_html(f"{rid}: {val.get('attempts', 0)}/3 attempts", variant)
            st.markdown(badge, unsafe_allow_html=True)
            for iss in val.get("issues") or []:
                st.markdown(f"- `[{iss.get('code')}]` `{iss.get('path')}`: {iss.get('message')}")

    st.subheader("On-Disk Audit Artifacts (`runs/<run_id>/`)")
    source = str(st.session_state.get("run_source_label", ""))
    artifacts = [] if os.getenv("TRIBUNAL_HOSTED") == "1" or source.startswith("Inspected Result:") else discover_run_audit_artifacts(run_id)
    if not artifacts:
        st.info(
            "No separate audit or log artifact files found on disk for this run. "
            "(Expected when viewing `contracts/example_run.json` or before backend artifacts are generated.)"
        )
    else:
        for art in artifacts:
            with st.expander(f"{art['name']} ({art['size_bytes']} bytes)"):
                name = art["name"].replace("\\", "/")
                failed_judge_artifact = any(
                    (name.startswith(f"attempts/{role}/") or name == f"{role}.md")
                    and not is_judgment_displayable(run_data, role)
                    for role in JUDGE_ORDER
                )
                if failed_judge_artifact:
                    st.info("Output for a failed or unvalidated judge is not displayed.")
                elif art["parsed"] is not None:
                    st.json(art["parsed"])
                else:
                    st.code(art["preview"])

    with st.expander("Result payload (failed judge outputs hidden)"):
        st.json(result_for_display(run_data))
