"""Downloads for the current session only."""

from __future__ import annotations

import json
from typing import Any, Dict

import streamlit as st

from ui.asset_loader import ADVOCATE_ORDER, JUDGE_ORDER, AssetPack
from ui.safety import DEPLOYMENT_SOURCE, download, export_snapshot, ensure_safe, hosted
from ui.theme import safe_text
from ui.data_service import (
    build_markdown_dossier,
    build_role_markdown_report,
    build_validation_csv,
    result_for_display,
)


def render_download_reports(run_data: Dict[str, Any], pack: AssetPack) -> None:
    st.subheader('Download reports')
    run_data = export_snapshot(run_data)
    try:
        ensure_safe(run_data)
    except ValueError:
        st.error('Downloads withheld: potentially private content detected.')
        return

    run_id = str(run_data.get("run_id", "example")).replace(" ", "_")
    source = str(st.session_state.get("run_source_label", ""))
    unverified = source.startswith(("Inspected Result:", "Saved Run:"))
    provenance_note = "> **UNVERIFIED SOURCE:** This report was created from an inspected file; its origin has not been authenticated.\n\n" if unverified else ""
    if source == DEPLOYMENT_SOURCE:
        provenance_note = "> **PREVIOUS AI RUN:** The configured deployment snapshot checksum matched. This does not independently authenticate its origin.\n\n"
    if hosted() and source != DEPLOYMENT_SOURCE:
        st.caption('Download any new result you want to keep before closing this session.')
    dossier_md = provenance_note + build_markdown_dossier(run_data, pack, unverified=unverified)
    snapshot = result_for_display(run_data)
    if unverified and isinstance(snapshot.get("audit"), dict):
        snapshot["audit"]["inspection_provenance"] = "unverified_file"
    elif source == DEPLOYMENT_SOURCE:
        snapshot["audit"]["inspection_provenance"] = "deployment_snapshot"
    run_json = json.dumps(snapshot, indent=2, ensure_ascii=False)
    val_csv = build_validation_csv(run_data)

    st.info(
        "All exported reports preserve separate judicial verdicts and never compute or append an aggregate verdict. Failed or unvalidated judge outputs are omitted."
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        download(
            label="Full Dossier (.md)",
            data=dossier_md,
            file_name=f"tribunal_dossier_{run_id}.md",
            mime="text/markdown",
            width="stretch",
        )
    with c2:
        download(
            label="Run Snapshot (.json)",
            data=run_json,
            file_name=f"tribunal_result_{run_id}.json",
            mime="application/json",
            width="stretch",
        )
    with c3:
        download(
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
            download(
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
            download(
                label=f"{label_j} (.md)",
                data=md_text_j,
                file_name=f"judge_{rid}_{run_id}.md",
                mime="text/markdown",
                key=f"dl_{rid}",
                width="stretch",
            )

    with st.expander("Preview Full Dossier Markdown"):
        st.markdown('<div class="bodycopy">' + safe_text(dossier_md) + '</div>', unsafe_allow_html=True)
