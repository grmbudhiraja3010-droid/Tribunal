"""Page 4: Three Independent Judge Reports (Simultaneous Side-by-Side View)."""

from __future__ import annotations

from typing import Any, Dict

import streamlit as st

from ui.asset_loader import ADVOCATE_ORDER, JUDGE_ORDER, VALID_EVIDENCE_IDS, AssetPack
from ui.data_service import ALLOWED_VERDICTS, is_judgment_displayable
from ui.theme import safe_text, status_badge_html

_SHORT_JUDGE_TITLES = {
    "kant": ("Judge A · Duty & Right", "Based on Kant"),
    "mill": ("Judge B · Harm & Liberty", "Based on Mill"),
    "arendt": ("Judge C · Power & Responsibility", "Based on Arendt"),
}


def _render_single_judge_column(
    rid: str,
    run_data: Dict[str, Any],
    pack: AssetPack,
    advocate_failed: bool,
) -> None:
    prof = pack.judge_profiles.get(rid)
    title, subtitle = _SHORT_JUDGE_TITLES.get(rid, (rid, ""))
    st.markdown(
        f"""
        <div class="judge-col-header">
            <div class="judge-col-title">{safe_text(title)}</div>
            <div class="judge-col-sub">{safe_text(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    validations = run_data.get("validations") or {}
    agent_states = run_data.get("agent_states") or {}
    ag_state = str(agent_states.get(rid, "")).upper()
    val = validations.get(rid)
    sub = (run_data.get("judges") or {}).get(rid)

    # Agent lifecycle + validation + semantic review badges
    badges = []
    if ag_state:
        ag_var = {"COMPLETED": "valid", "RUNNING": "gold", "PENDING": "navy", "SKIPPED": "warn", "FAILED": "fail"}.get(ag_state, "navy")
        badges.append(status_badge_html(f"State: {ag_state}", ag_var))

    if isinstance(val, dict):
        valid = bool(val.get("valid"))
        sem = str(val.get("semantic_status", "not_run"))
        badges.append(status_badge_html("VALID" if valid else "INVALID", "valid" if valid else "fail"))
        badges.append(status_badge_html(f"Attempts: {val.get('attempts', 0)}/3", "navy"))
        s_variant = {"passed": "valid", "not_run": "warn", "failed": "fail", "error": "fail"}.get(sem, "warn")
        s_label = {"not_run": "UNEVALUATED (not_run)", "passed": "PASSED", "failed": "FAILED", "error": "ERROR (UNEVALUATED)"}.get(sem, sem.upper())
        badges.append(status_badge_html(f"Semantic: {s_label}", s_variant))
    else:
        badges.append(status_badge_html("No Validation Record", "warn"))

    st.markdown(" ".join(badges), unsafe_allow_html=True)

    if isinstance(val, dict):
        sem_val = str(val.get("semantic_status", "not_run"))
        if sem_val == "not_run":
            st.caption("Semantic review is UNEVALUATED (`not_run`); philosophical adherence & factual entailment are not semantically verified.")
        elif sem_val == "error":
            st.error("Semantic evaluator errored; this judgment is NOT validated.")
        elif sem_val == "failed":
            st.error("Semantic evaluator rejected this output.")

    # Explicit failure / skipped / empty states (never a default verdict)
    if not isinstance(sub, dict) or not is_judgment_displayable(run_data, rid):
        if ag_state == "FAILED" or (isinstance(val, dict) and val.get("valid") is False):
            st.markdown('<div class="verdict-seal verdict-failed">FAILED — NO VERDICT</div>', unsafe_allow_html=True)
            issues = (val or {}).get("issues") or []
            detail = "; ".join(f"[{i.get('code')}] {i.get('message')}" for i in issues) if issues else "Validation or execution failed."
            st.error(f"Judge `{rid}` failed after {(val or {}).get('attempts', 0)} attempt(s): {detail}")
        elif run_data.get("execution_state") == "FAILED" and not validations:
            st.markdown('<div class="verdict-seal verdict-failed">EXECUTION FAILED — NO VERDICT</div>', unsafe_allow_html=True)
            st.error("No ruling is available for this execution.")
        elif ag_state == "SKIPPED" or advocate_failed:
            st.markdown('<div class="verdict-seal verdict-failed">SKIPPED — NO VERDICT</div>', unsafe_allow_html=True)
            st.warning("Judge skipped because one or more advocate submissions failed.")
        elif run_data.get("status") == "failed" or run_data.get("execution_state") == "FAILED":
            st.markdown('<div class="verdict-seal verdict-failed">EXECUTION FAILED</div>', unsafe_allow_html=True)
            st.error("No ruling produced because the Tribunal execution failed.")
        else:
            st.info(f"No ruling recorded for `{rid}` in this run.")
        if prof:
            with st.expander("Profile Framework & Questions"):
                st.markdown(f"**Main Focus:** {prof.main_focus}")
                for q in prof.questions:
                    st.markdown(f"- **Q{q.number}.** {q.text}")
        return

    verdict = str(sub.get("verdict", ""))
    if verdict == "JUSTIFIED":
        seal_cls = "verdict-justified"
    elif verdict == "NOT JUSTIFIED":
        seal_cls = "verdict-not-justified"
    else:
        seal_cls = "verdict-failed"
        st.error(f"Invalid verdict format `{verdict}`.")

    st.markdown(f'<div class="verdict-seal {seal_cls}">VERDICT: {safe_text(verdict)}</div>', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="judicial-card">
            <div class="judicial-label">7. Main Principle</div>
            <div>{safe_text(sub.get("main_principle", ""))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    reasons = sub.get("reasons") or []
    st.markdown("**8. Factual Reasons (>= 2)**")
    if len(reasons) < 2:
        st.error(f"Expected >= 2 reasons; found {len(reasons)}.")
    for idx, r in enumerate(reasons, start=1):
        if not isinstance(r, dict):
            continue
        eids = r.get("evidence_ids") or []
        eid_badges = " ".join(
            status_badge_html(str(eid), "navy" if eid in VALID_EVIDENCE_IDS else "fail")
            for eid in eids
        )
        st.markdown(
            f"""
            <div class="judicial-card">
                <div class="judicial-label">Reason {idx} &nbsp; {eid_badges}</div>
                <div>{safe_text(r.get("text", ""))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        f"""
        <div class="judicial-card">
            <div class="judicial-label">9. Strongest Objection &amp; Response</div>
            <strong>Objection:</strong> {safe_text(sub.get("strongest_objection", ""))}<br/><br/>
            <strong>Response:</strong> {safe_text(sub.get("response", ""))}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="judicial-card-gold">
            <div class="judicial-label">10. Decisive Doubt (Flip Assumption)</div>
            <div>{safe_text(sub.get("doubt", ""))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    audit = sub.get("audit") or {}
    with st.expander(f"Audit & Framework ({rid})"):
        if prof:
            st.markdown(f"**Main Focus:** {prof.main_focus}")
            st.markdown("**Books:** " + "; ".join(b.title for b in prof.books))
            st.markdown(f"**Limits:** {prof.limits}")
        q_ans = audit.get("question_answers") or {}
        if q_ans:
            st.markdown("**Profile Question Answers:**")
            for qk, qv in q_ans.items():
                st.markdown(f"- **Q{qk}:** {qv}")
        st.markdown(f"**Argument References:** {', '.join(audit.get('argument_references') or []) or 'None'}")
        st.markdown(f"**Principle References:** {', '.join(audit.get('principle_references') or []) or 'None'}")
        claims = audit.get("claims") or []
        if claims:
            st.markdown(f"**Claims ({len(claims)}):**")
            for c_idx, claim in enumerate(claims, start=1):
                if isinstance(claim, dict):
                    raw_kind = claim.get("kind", "?")
                    kind_str = getattr(raw_kind, "value", raw_kind)
                    st.markdown(
                        f"{c_idx}. `{kind_str}` — {claim.get('text', '')} *(Evidence: {', '.join(claim.get('evidence_ids') or []) or 'none'})*"
                    )


def render_judge_reports(run_data: Dict[str, Any], pack: AssetPack) -> None:
    st.markdown(
        """
        <div class="tribunal-banner">
            <div class="tribunal-banner-kicker">ASSETS 06–08 · SIDE-BY-SIDE INDEPENDENT RULINGS</div>
            <div class="tribunal-banner-title" role="heading" aria-level="1">Three Independent Judge Reports</div>
            <div class="tribunal-banner-sub">All three verdicts are displayed side by side without voting, averaging, or merging. The final moral judgment remains yours.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    validations = run_data.get("validations") or {}
    exec_state = str(run_data.get("execution_state") or "").upper()
    failed_advs = [
        rid for rid in ADVOCATE_ORDER
        if rid in validations and validations[rid].get("valid") is False
    ]
    if failed_advs:
        st.error(
            "Advocate validation failure ("
            + ", ".join(failed_advs)
            + "): all judicial evaluations were halted. No default verdicts are produced."
        )
    elif exec_state == "PARTIAL_FAILURE":
        st.warning(
            "PARTIAL_FAILURE: One or more judges failed validation; independent rulings from surviving judges are preserved side by side."
        )
    elif exec_state == "FAILED" or run_data.get("status") == "failed":
        st.error(f"Execution FAILED: {run_data.get('error') or 'No judge verdicts were produced.'}")

    # Side-by-side 3-column simultaneous presentation (PROF-05 / Slide 8 #4)
    cols = st.columns(3)
    for col, rid in zip(cols, JUDGE_ORDER):
        with col:
            _render_single_judge_column(rid, run_data, pack, advocate_failed=bool(failed_advs))
