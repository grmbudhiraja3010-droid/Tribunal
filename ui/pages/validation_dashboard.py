"""Page 5: Validation Dashboard."""

from __future__ import annotations

from typing import Any, Dict, List

import streamlit as st

from ui.asset_loader import ADVOCATE_ORDER, JUDGE_ORDER, AssetPack
from ui.data_service import inspect_run_contract_health, load_contracts
from ui.theme import render_judicial_table_html, safe_text, status_badge_html


def render_validation_dashboard(run_data: Dict[str, Any], pack: AssetPack) -> None:
    st.markdown(
        """
        <div class="tribunal-banner">
            <div class="tribunal-banner-kicker">CONTRACT &amp; REQUIREMENT VERIFICATION</div>
            <div class="tribunal-banner-title" role="heading" aria-level="1">Validation Dashboard</div>
            <div class="tribunal-banner-sub">Inspect per-role schema validity, semantic review status, contract invariants, and requirements 1–44 coverage.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    validations = run_data.get("validations") or {}
    health = inspect_run_contract_health(run_data)

    total_roles = len(ADVOCATE_ORDER) + len(JUDGE_ORDER)
    valid_count = sum(1 for v in validations.values() if isinstance(v, dict) and v.get("valid") is True)
    failed_count = sum(1 for v in validations.values() if isinstance(v, dict) and v.get("valid") is False)
    total_issues = sum(len(v.get("issues") or []) for v in validations.values() if isinstance(v, dict))

    exec_state = str(run_data.get("execution_state") or run_data.get("status") or "unknown").upper()
    agent_states = run_data.get("agent_states") or {}

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Execution State", exec_state)
    c2.metric("Validated Roles", f"{valid_count} / {total_roles}")
    c3.metric("Failed Validations", str(failed_count))
    c4.metric("Recorded Issues", str(total_issues))

    if health["not_run_semantic_roles"]:
        st.warning(
            "Semantic review is **UNEVALUATED (`not_run`)** for: "
            + ", ".join(health["not_run_semantic_roles"])
            + ". Structural validation passed, which is NOT semantic approval of factual support or philosophical adherence."
        )

    st.subheader("Per-Role Validation Matrix")
    if not validations:
        st.info("No validation records are present in this run (`validations: {}`).")
    else:
        rows: List[List[Any]] = []
        ordered_roles = list(ADVOCATE_ORDER) + list(JUDGE_ORDER)
        extra_roles = [r for r in validations.keys() if r not in ordered_roles]
        for rid in ordered_roles + extra_roles:
            val = validations.get(rid)
            if not isinstance(val, dict):
                continue
            sem_raw = str(val.get("semantic_status", "not_run"))
            sem_display = {
                "not_run": "UNEVALUATED (not_run)",
                "error": "ERROR (NOT VALIDATED)",
                "failed": "FAILED",
                "passed": "PASSED",
            }.get(sem_raw, sem_raw.upper())
            rows.append(
                [
                    rid,
                    str(agent_states.get(rid, "—")),
                    "Yes" if val.get("valid") else "No",
                    f"{val.get('attempts', 0)} / 3",
                    sem_display,
                    len(val.get("issues") or []),
                ]
            )
        if rows:
            st.markdown(
                render_judicial_table_html(
                    ["Role ID", "Agent State", "Valid", "Attempts", "Semantic Status", "Issues"],
                    rows,
                ),
                unsafe_allow_html=True,
            )

        for rid, val in validations.items():
            if not isinstance(val, dict):
                continue
            issues = val.get("issues") or []
            if issues:
                with st.expander(f"Issues for {rid} ({len(issues)})", expanded=True):
                    for iss in issues:
                        st.markdown(
                            f"- **[{iss.get('code', 'ERR')}]** `{iss.get('path', '$')}` — {iss.get('message', '')}"
                        )

    st.subheader("Frontend Contract & Invariant Checks")
    fe_issues = health["issues"]
    if not fe_issues:
        st.success("No structural contract violations detected by frontend inspection.")
    else:
        for iss in fe_issues:
            badge = status_badge_html(iss["severity"].upper(), "fail" if iss["severity"] == "error" else "warn")
            st.markdown(
                f"{badge} `{safe_text(iss['path'])}` — {safe_text(iss['message'])}",
                unsafe_allow_html=True,
            )

    with st.expander("Requirements 1–44 Reference & Contract Schemas"):
        st.markdown(f"**Parsed Requirements Count:** {len(pack.requirements)} / 44")
        req_rows = [
            {
                "Req #": num,
                "Category": req.category,
                "Evidence ID": req.evidence_id or "—",
                "Description": req.text,
            }
            for num, req in sorted(pack.requirements.items())
        ]
        st.dataframe(req_rows, width="stretch", hide_index=True)
        try:
            contracts = load_contracts()
            st.markdown("**Loaded Contract Schemas:** " + ", ".join(f"`{k}`" for k in contracts.keys()))
        except Exception as exc:
            st.error(f"Could not read contracts: {exc}")
