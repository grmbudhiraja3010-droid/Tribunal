"""Page 7: Downloadable Reports."""

from __future__ import annotations

import json
from typing import Any, Dict

import streamlit as st

from ui.asset_loader import ADVOCATE_ORDER, JUDGE_ORDER, AssetPack
from ui.data_service import (
    build_markdown_dossier,
    build_role_markdown_report,
    build_validation_csv,
    result_for_display,
)


def render_download_reports(run_data: Dict[str, Any], pack: AssetPack) -> None:
    st.markdown(
        """
        <div class="tribunal-banner">
            <div class="tribunal-banner-kicker">COURT ARCHIVE &amp; EXPORTS</div>
            <div class="tribunal-banner-title" role="heading" aria-level="1">Downloadable Reports</div>
            <div class="tribunal-banner-sub">Export the complete Tribunal dossier, JSON audit snapshot, validation CSV, and individual role briefs.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    run_id = str(run_data.get("run_id", "example")).replace(" ", "_")
    source = str(st.session_state.get("run_source_label", ""))
    unverified = source.startswith(("Inspected Result:", "Saved Run:"))
    provenance_note = "> **UNVERIFIED SOURCE:** This report was created from an inspected file; its origin has not been authenticated.\n\n" if unverified else ""
    dossier_md = provenance_note + build_markdown_dossier(run_data, pack, unverified=unverified)
    snapshot = result_for_display(run_data)
    if unverified and isinstance(snapshot.get("audit"), dict):
        snapshot["audit"]["inspection_provenance"] = "unverified_file"
    run_json = json.dumps(snapshot, indent=2, ensure_ascii=False)
    val_csv = build_validation_csv(run_data)

    st.info(
        "All exported reports preserve separate judicial verdicts and never compute or append an aggregate verdict. Failed or unvalidated judge outputs are omitted."
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.download_button(
            label="Full Dossier (.md)",
            data=dossier_md,
            file_name=f"tribunal_dossier_{run_id}.md",
            mime="text/markdown",
            width="stretch",
        )
    with c2:
        st.download_button(
            label="Run Snapshot (.json)",
            data=run_json,
            file_name=f"tribunal_result_{run_id}.json",
            mime="application/json",
            width="stretch",
        )
    with c3:
        st.download_button(
            label="Validation Log (.csv)",
            data=val_csv,
            file_name=f"tribunal_validations_{run_id}.csv",
            mime="text/csv",
            width="stretch",
        )

    st.subheader("Individual Role Reports")
    col_adv, col_jdg = st.columns(2)
    with col_adv:
        st.markdown("**Advocate Briefs**")
        for rid in ADVOCATE_ORDER:
            prof = pack.advocate_profiles.get(rid)
            label = prof.display_name if prof else rid
            md_text = provenance_note + build_role_markdown_report(rid, run_data, pack, unverified=unverified)
            st.download_button(
                label=f"{label} (.md)",
                data=md_text,
                file_name=f"advocate_{rid}_{run_id}.md",
                mime="text/markdown",
                key=f"dl_{rid}",
                width="stretch",
            )

    with col_jdg:
        st.markdown("**Independent Judge Rulings**")
        judge_short = {
            "kant": "Judge A · Kant",
            "mill": "Judge B · Mill",
            "arendt": "Judge C · Arendt",
        }
        for rid in JUDGE_ORDER:
            label_j = judge_short.get(rid, rid)
            md_text_j = provenance_note + build_role_markdown_report(rid, run_data, pack, unverified=unverified)
            st.download_button(
                label=f"{label_j} (.md)",
                data=md_text_j,
                file_name=f"judge_{rid}_{run_id}.md",
                mime="text/markdown",
                key=f"dl_{rid}",
                width="stretch",
            )

    with st.expander("Preview Full Dossier Markdown"):
        st.markdown(dossier_md)
