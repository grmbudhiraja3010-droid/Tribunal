"""Page 3: Four Individual Advocate Arguments."""

from __future__ import annotations

from typing import Any, Dict

import streamlit as st

from ui.asset_loader import ADVOCATE_ORDER, VALID_EVIDENCE_IDS, AssetPack
from ui.data_service import sentence_count_estimate, word_count
from ui.theme import safe_text, status_badge_html


def _render_validation_banner(role_id: str, run_data: Dict[str, Any]) -> None:
    validations = run_data.get("validations") or {}
    agent_states = run_data.get("agent_states") or {}
    ag_state = str(agent_states.get(role_id, "")).upper()
    val = validations.get(role_id)
    if not isinstance(val, dict):
        if ag_state in ("FAILED", "SKIPPED"):
            st.error(f"Agent `{role_id}` state: `{ag_state}`. No validated submission.")
        else:
            st.warning(f"No validation record found for `{role_id}`. Output cannot be treated as validated.")
        return

    valid = val.get("valid")
    attempts = val.get("attempts", 0)
    sem = str(val.get("semantic_status", "not_run"))
    badges = []
    if ag_state:
        ag_var = {"COMPLETED": "valid", "RUNNING": "gold", "PENDING": "navy", "SKIPPED": "warn", "FAILED": "fail"}.get(ag_state, "navy")
        badges.append(status_badge_html(f"State: {ag_state}", ag_var))
    badges.append(status_badge_html("VALID" if valid else "INVALID", "valid" if valid else "fail"))
    badges.append(status_badge_html(f"Attempts: {attempts}/3", "navy"))
    sem_variant = {"passed": "valid", "not_run": "warn", "failed": "fail", "error": "fail"}.get(sem, "warn")
    sem_label = {
        "not_run": "UNEVALUATED (not_run)",
        "passed": "PASSED",
        "failed": "FAILED",
        "error": "ERROR (UNEVALUATED)",
    }.get(sem, sem.upper())
    badges.append(status_badge_html(f"Semantic Review: {sem_label}", sem_variant))
    st.markdown(" ".join(badges), unsafe_allow_html=True)

    if sem == "not_run":
        st.caption("Semantic review is UNEVALUATED (`not_run`); factual accuracy and philosophical fidelity have not been semantically verified.")
    elif sem == "error":
        st.error("Semantic evaluator errored; this submission is NOT validated.")
    elif sem == "failed":
        st.error("Semantic evaluator rejected this submission.")


def render_advocate_arguments(run_data: Dict[str, Any], pack: AssetPack) -> None:
    st.markdown(
        """
        <div class="tribunal-banner">
            <div class="tribunal-banner-kicker">ASSETS 02–05 · ISOLATED ADVOCATE SUBMISSIONS</div>
            <div class="tribunal-banner-title" role="heading" aria-level="1">Four Individual Advocate Arguments</div>
            <div class="tribunal-banner-sub">Each advocate receives only the neutral charge sheet and argues independently without seeing peers' submissions.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    advocates_data = run_data.get("advocates") or {}
    tab_labels = []
    for rid in ADVOCATE_ORDER:
        prof = pack.advocate_profiles.get(rid)
        tab_labels.append(prof.display_name if prof else rid)

    tabs = st.tabs(tab_labels)
    for tab, rid in zip(tabs, ADVOCATE_ORDER):
        with tab:
            prof = pack.advocate_profiles.get(rid)
            if prof:
                st.markdown(
                    f"""
                    <div class="judicial-card-gold">
                        <div class="judicial-label">{safe_text(prof.side_subtitle)}</div>
                        <strong>Task:</strong> {safe_text(prof.fields.get("Task", ""))}<br/>
                        <strong>Tone:</strong> {safe_text(prof.fields.get("Tone", ""))}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.expander("Advocate Profile Rules (Mandatory Admissions, Must Not & Blind Spots)"):
                    for field_name in ("Background", "Values", "Key evidence to stress", "How to argue", "Must admit", "Blind spots", "Must not"):
                        if field_name in prof.fields:
                            st.markdown(f"**{field_name}:** {prof.fields[field_name]}")

            _render_validation_banner(rid, run_data)
            sub = advocates_data.get(rid)
            if not isinstance(sub, dict):
                st.info(
                    f"No submission is present for **{prof.display_name if prof else rid}** (`{rid}`) in run `{run_data.get('run_id', '')}`."
                )
                continue

            # 1. Position
            position = str(sub.get("position", ""))
            sent_est = sentence_count_estimate(position)
            sent_badge = status_badge_html(
                f"~{sent_est} sentence(s)",
                "valid" if sent_est == 1 else "warn",
            )
            st.markdown(
                f"""
                <div class="judicial-card">
                    <div class="judicial-label">1. Position (Req 1 — Single Sentence) {sent_badge}</div>
                    <div>{safe_text(position)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # 2. Three Arguments
            st.markdown("### 2. Arguments Backed by Charge Sheet Facts (Req 2)")
            args = sub.get("arguments") or []
            if len(args) != 3:
                st.error(f"Expected exactly 3 arguments; found {len(args)}.")
            for idx, arg in enumerate(args, start=1):
                if not isinstance(arg, dict):
                    continue
                eids = arg.get("evidence_ids") or []
                badges = " ".join(
                    status_badge_html(str(eid), "navy" if eid in VALID_EVIDENCE_IDS else "fail")
                    for eid in eids
                )
                st.markdown(
                    f"""
                    <div class="judicial-card">
                        <div class="judicial-label">Argument {idx} &nbsp; {badges}</div>
                        <div>{safe_text(arg.get("text", ""))}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.expander(f"Cited Facts for Argument {idx}"):
                    for eid in eids:
                        if eid in pack.facts:
                            st.markdown(f"- **{eid}:** {pack.facts[eid]}")
                        else:
                            st.error(f"Invalid citation `{eid}` (not in F11–F18).")

            # 3. Strongest point against you + response
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(
                    f"""
                    <div class="judicial-card">
                        <div class="judicial-label">3a. Strongest Point Against You (Req 3)</div>
                        <div>{safe_text(sub.get("strongest_opposition", ""))}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with c2:
                st.markdown(
                    f"""
                    <div class="judicial-card">
                        <div class="judicial-label">3b. Advocate Response (Req 3)</div>
                        <div>{safe_text(sub.get("response", ""))}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # 4. Doubt
            st.markdown(
                f"""
                <div class="judicial-card">
                    <div class="judicial-label">4. Key Doubt / "What If" (Req 4)</div>
                    <div>{safe_text(sub.get("doubt", ""))}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # 5. Closing (<= 120 words)
            closing = str(sub.get("closing", ""))
            wc = word_count(closing)
            wc_badge = status_badge_html(f"{wc} / 120 words", "valid" if 0 < wc <= 120 else "fail")
            st.markdown(
                f"""
                <div class="judicial-card-gold">
                    <div class="judicial-label">5. Closing Statement (Req 5) {wc_badge}</div>
                    <div>{safe_text(closing)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Audit Trail
            audit = sub.get("audit") or {}
            with st.expander("Structured Audit Trail (Claims, Alternatives, Admissions & Question Answers)"):
                claims = audit.get("claims") or []
                st.markdown(f"**Claims ({len(claims)}):**")
                for c_idx, claim in enumerate(claims, start=1):
                    if isinstance(claim, dict):
                        ev_str = ", ".join(claim.get("evidence_ids") or []) or "none"
                        raw_kind = claim.get("kind", "?")
                        kind_str = getattr(raw_kind, "value", raw_kind)
                        st.markdown(
                            f"{c_idx}. `{kind_str}` — {claim.get('text', '')} *(Evidence: {ev_str})*"
                        )
                alts = audit.get("alternatives") or []
                if alts:
                    st.markdown(f"**Alternatives Evaluated ({len(alts)}):**")
                    for alt in alts:
                        if isinstance(alt, dict):
                            st.markdown(
                                f"- **{alt.get('name', '')}** | Feasibility: {alt.get('feasibility', '')} | "
                                f"Time: {alt.get('time_available', '')} | Forces: {alt.get('control_of_forces', '')} | "
                                f"Failure Cost: {alt.get('failure_consequences', '')} | Evidence: {', '.join(alt.get('evidence_ids') or [])}"
                            )
                st.markdown(f"**Admissions Addressed:** {', '.join(audit.get('admissions_addressed') or []) or 'None recorded'}")
                st.markdown(f"**Requirements Addressed:** {', '.join(audit.get('requirements_addressed') or []) or 'None recorded'}")
                q_ans = audit.get("question_answers") or {}
                if q_ans:
                    st.markdown("**Question Answers:**")
                    for qk, qv in q_ans.items():
                        st.markdown(f"- **{qk}:** {qv}")
