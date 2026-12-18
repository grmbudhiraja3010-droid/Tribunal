"""Page 1: Case Overview, Charge-Sheet Input Status, and Execution Roster."""

from __future__ import annotations

from typing import Any, Dict

import streamlit as st

from ui.asset_loader import ADVOCATE_ORDER, JUDGE_ORDER, AssetPack
from ui.data_service import inspect_run_contract_health, is_judgment_displayable, is_role_validated
from ui.theme import safe_text, status_badge_html


def _agent_state_variant(state: str) -> str:
    return {
        "COMPLETED": "valid",
        "RUNNING": "gold",
        "PENDING": "navy",
        "SKIPPED": "warn",
        "FAILED": "fail",
    }.get(state, "navy")


def render_case_overview(run_data: Dict[str, Any], pack: AssetPack) -> None:
    st.markdown(
        f"""
        <div class="tribunal-banner">
            <div class="tribunal-banner-kicker">{safe_text(pack.case_banner or "CASE TRB-JS-001 · TRIBUNAL")}</div>
            <div class="tribunal-banner-title" role="heading" aria-level="1">Case Overview — The Killing of Daenerys Targaryen</div>
            <div class="tribunal-banner-sub">{safe_text(pack.purpose)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    health = inspect_run_contract_health(run_data)
    exec_state = str(run_data.get("execution_state") or run_data.get("status") or "UNKNOWN").upper()
    mode = str(run_data.get("mode", "unknown"))
    run_id = str(run_data.get("run_id", "unknown"))
    error_msg = run_data.get("error")
    agent_states = run_data.get("agent_states") or {}

    # Pre-run Charge-Sheet Status Banner (shows what input is staged for Run Tribunal)
    cs_valid = st.session_state.get("charge_sheet_valid", True)
    cs_msg = st.session_state.get(
        "charge_sheet_message",
        "Bundled canonical TRB-JS-001 charge sheet ready.",
    )
    cs_label = st.session_state.get("charge_sheet_source_label", "Bundled TRB-JS-001")
    if cs_valid:
        st.markdown(
            f"""
            <div class="judicial-card-gold">
                <div class="judicial-label">Active Charge-Sheet Input {status_badge_html("VALIDATED INPUT", "valid")}</div>
                <strong>Source:</strong> {safe_text(cs_label)}<br/>
                <span>{safe_text(cs_msg)}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.error(f"Charge-Sheet Input Rejected ({cs_label}): {cs_msg}")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Execution State", exec_state)
    with col2:
        st.metric("Run Mode", mode.upper())
    with col3:
        valid_adv = sum(1 for r in ADVOCATE_ORDER if r in (run_data.get("advocates") or {}) and is_role_validated(run_data, r))
        st.metric("Validated Advocates", f"{valid_adv} / 4")
    with col4:
        valid_jdg = sum(1 for r in JUDGE_ORDER if r in (run_data.get("judges") or {}) and is_role_validated(run_data, r))
        st.metric("Independent Judges", f"{valid_jdg} / 3")

    if error_msg:
        if exec_state == "FAILED" or run_data.get("status") == "failed":
            st.error(f"Execution Failed (`{run_id}`): {error_msg}")
        else:
            st.warning(f"Run Notice (`{run_id}`): {error_msg}")

    if health["not_run_semantic_roles"]:
        st.info(
            "Semantic review is **UNEVALUATED (`not_run`)** for: "
            + ", ".join(health["not_run_semantic_roles"])
            + ". Structural validation alone does not guarantee factual accuracy."
        )

    st.subheader("Charge Sheet Record")
    fields_col1, fields_col2 = st.columns(2)
    ordered_keys = [
        "Case ID",
        "Source",
        "Defendant",
        "Deceased",
        "Allowed verdicts",
        "Type of judgment",
        "What happened",
        "Question",
    ]
    for idx, key in enumerate(ordered_keys):
        val = pack.case_fields.get(key)
        if not val:
            continue
        target_col = fields_col1 if idx < 4 else fields_col2
        with target_col:
            st.markdown(
                f"""
                <div class="judicial-card">
                    <div class="judicial-label">{safe_text(key)}</div>
                    <div>{safe_text(val)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if pack.note_to_judges:
        st.markdown(
            f"""
            <div class="judicial-card-gold">
                <div class="judicial-label">Note to the Judges</div>
                <div>{safe_text(pack.note_to_judges)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("Tribunal Independence & Procedure")
    p_col1, p_col2 = st.columns(2)
    with p_col1:
        st.markdown(
            f"""
            <div class="judicial-card">
                <div class="judicial-label">Sequencing & Isolation</div>
                <div>{safe_text(pack.sequence)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with p_col2:
        st.markdown(
            f"""
            <div class="judicial-card">
                <div class="judicial-label">About the Philosophical Judges</div>
                <div>{safe_text(pack.about_the_judges)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("Open Questions Under Deliberation (Items 19–24)")
    q_cols = st.columns(2)
    for idx, req in enumerate(pack.open_questions):
        with q_cols[idx % 2]:
            st.markdown(
                f"""
                <div class="judicial-card">
                    {status_badge_html(f"Req {req.number}", "gold")}
                    <div style="margin-top:0.4rem;">{safe_text(req.text)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.subheader("Roster Status (No Aggregate Verdict Produced)")
    r_col1, r_col2 = st.columns(2)
    advocates = run_data.get("advocates") or {}
    judges = run_data.get("judges") or {}
    validations = run_data.get("validations") or {}

    with r_col1:
        st.markdown("**Four Advocates (Independent Submissions)**")
        for rid in ADVOCATE_ORDER:
            prof = pack.advocate_profiles.get(rid)
            name = prof.display_name if prof else rid
            val = validations.get(rid) or {}
            ag_state = str(agent_states.get(rid, "")).upper()
            present = rid in advocates
            if ag_state in ("FAILED", "SKIPPED"):
                badge = status_badge_html(ag_state, _agent_state_variant(ag_state))
            elif present and val.get("valid") is True:
                badge = status_badge_html("VALIDATED", "valid")
            elif present:
                badge = status_badge_html("UNVALIDATED", "warn")
            elif rid in validations and val.get("valid") is False:
                badge = status_badge_html("FAILED", "fail")
            else:
                badge = status_badge_html(ag_state or "NOT EXECUTED", "navy")
            st.markdown(f"- {badge} **{safe_text(name)}** (`{safe_text(rid)}`)", unsafe_allow_html=True)

    with r_col2:
        st.markdown("**Three Judges (Separate Rulings Never Merged)**")
        for rid in JUDGE_ORDER:
            prof_j = pack.judge_profiles.get(rid)
            name_j = prof_j.display_name if prof_j else rid
            val_j = validations.get(rid) or {}
            ag_state_j = str(agent_states.get(rid, "")).upper()
            sub_j = judges.get(rid)
            if isinstance(sub_j, dict) and is_judgment_displayable(run_data, rid):
                verdict = str(sub_j.get("verdict", "UNKNOWN"))
                if val_j.get("valid") is not True:
                    v_variant = "warn"
                elif verdict == "JUSTIFIED":
                    v_variant = "valid"
                elif verdict == "NOT JUSTIFIED":
                    v_variant = "fail"
                else:
                    v_variant = "warn"
                badge = status_badge_html(verdict, v_variant)
            elif ag_state_j in ("FAILED", "SKIPPED"):
                badge = status_badge_html(ag_state_j, _agent_state_variant(ag_state_j))
            elif rid in validations and val_j.get("valid") is False:
                badge = status_badge_html("FAILED", "fail")
            else:
                badge = status_badge_html(ag_state_j or "NO RULING", "navy")
            st.markdown(f"- {badge} **{safe_text(name_j)}** (`{safe_text(rid)}`)", unsafe_allow_html=True)
