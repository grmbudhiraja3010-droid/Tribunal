"""Streamlit page renderers for Tribunal AI."""

from ui.pages.advocate_arguments import render_advocate_arguments
from ui.pages.case_overview import render_case_overview
from ui.pages.download_reports import render_download_reports
from ui.pages.evidence_registry import render_evidence_registry
from ui.pages.execution_logs import render_execution_logs
from ui.pages.judge_reports import render_judge_reports
from ui.pages.validation_dashboard import render_validation_dashboard

__all__ = [
    "render_case_overview",
    "render_evidence_registry",
    "render_advocate_arguments",
    "render_judge_reports",
    "render_validation_dashboard",
    "render_execution_logs",
    "render_download_reports",
]
