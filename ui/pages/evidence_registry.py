"""Page 2: Evidence Registry (Agreed Factual Record F11-F18 & Evidence Rules 25-29)."""

from __future__ import annotations

from typing import Any, Dict

import streamlit as st

from ui.asset_loader import VALID_EVIDENCE_IDS, AssetPack
from ui.data_service import collect_evidence_citations
from ui.theme import safe_text, status_badge_html


def render_evidence_registry(run_data: Dict[str, Any], pack: AssetPack) -> None:
    st.markdown(
        """
        <div class="tribunal-banner">
            <div class="tribunal-banner-kicker">ASSET 01 · AGREED FACTUAL RECORD</div>
            <div class="tribunal-banner-title" role="heading" aria-level="1">Evidence Registry (F11–F18)</div>
            <div class="tribunal-banner-sub">Verified record of agreed facts, admissibility rules, and role citation trace.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    citations = collect_evidence_citations(run_data)
    unknown_ids = [k for k in citations if k not in VALID_EVIDENCE_IDS]

    if unknown_ids:
        st.error(
            "Invalid or unrecognized evidence identifiers detected in the active run: "
            + ", ".join(unknown_ids)
        )

    st.info(
        "Per API Contract: a valid evidence identifier (F11–F18) does not by itself prove that a claim is supported. "
        "Review claim kinds (`FACT`, `INFERENCE`, `PREDICTION`, `COUNTERFACTUAL`, `NORMATIVE`, `PROFILE_CONCESSION`) and semantic review status."
    )

    filter_mode = st.radio(
        "Filter Agreed Facts",
        ["All Facts (F11–F18)", "Cited in Current Run", "Uncited in Current Run"],
        horizontal=True,
    )

    st.subheader("Agreed Factual Record")
    for fid in VALID_EVIDENCE_IDS:
        fact_text = pack.facts.get(fid, "")
        cites = citations.get(fid, [])
        if filter_mode == "Cited in Current Run" and not cites:
            continue
        if filter_mode == "Uncited in Current Run" and cites:
            continue

        cite_badge = status_badge_html(f"{len(cites)} citations", "gold" if cites else "navy")
        st.markdown(
            f"""
            <div class="judicial-card">
                {status_badge_html(fid, "navy")} {cite_badge}
                <div style="margin-top:0.5rem;">{safe_text(fact_text)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if cites:
            with st.expander(f"Inspect {len(cites)} citation(s) to {fid}"):
                for item in cites:
                    st.markdown(
                        f"- **{item['role_id']}** ({item['role_type']}) · `{item['source']}`: {item['snippet']}"
                    )

    if unknown_ids:
        st.subheader("Non-Standard / Invalid Evidence Citations Found")
        for bad_id in unknown_ids:
            with st.expander(f"Invalid ID: {bad_id} ({len(citations[bad_id])} references)"):
                for item in citations[bad_id]:
                    st.markdown(
                        f"- **{item['role_id']}** ({item['role_type']}) · `{item['source']}`: {item['snippet']}"
                    )

    st.subheader("Rules for Using Evidence (Items 25–29)")
    for req in pack.evidence_rules:
        st.markdown(
            f"""
            <div class="judicial-card">
                {status_badge_html(f"Rule {req.number}", "gold")}
                <span style="margin-left:0.4rem;">{safe_text(req.text)}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"""
            <div class="judicial-card-gold">
                <div class="judicial-label">What Counts as Evidence</div>
                <div>{safe_text(pack.what_counts_as_evidence)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="judicial-card-gold">
                <div class="judicial-label">Not Allowed as Evidence</div>
                <div>{safe_text(pack.not_allowed_as_evidence)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
