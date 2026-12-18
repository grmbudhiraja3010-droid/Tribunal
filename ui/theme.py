"""Judicial theme styling and safe HTML rendering helpers for the Tribunal UI."""

from __future__ import annotations

import html
from typing import Any, Iterable, Sequence

PALETTE = {
    "navy_deep": "#0F1E36",
    "navy_mid": "#1B3154",
    "navy_muted": "#34496E",
    "ivory_bg": "#FAF7F0",
    "ivory_card": "#F2ECE1",
    "ivory_border": "#DED5C3",
    "gold_muted": "#B59449",
    "gold_light": "#E8DCC0",
    "ink_dark": "#162033",
    "ink_muted": "#4A5568",
    "status_valid": "#1E5631",
    "status_valid_bg": "#E6F2EA",
    "status_warn": "#8A5A00",
    "status_warn_bg": "#FDF3DC",
    "status_fail": "#7F1D1D",
    "status_fail_bg": "#FBEAEA",
}


def safe_text(value: Any) -> str:
    """Escape untrusted model or file text before embedding in HTML blocks."""
    if value is None:
        return ""
    if hasattr(value, "value"):
        value = value.value
    return html.escape(str(value), quote=True)


def render_judicial_table_html(headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> str:
    """Render a crisp light-theme judicial HTML table immune to Streamlit dark-theme canvas issues."""
    th_cells = "".join(f"<th>{safe_text(h)}</th>" for h in headers)
    body_rows = []
    for row in rows:
        tds = "".join(f"<td>{safe_text(cell)}</td>" for cell in row)
        body_rows.append(f"<tr>{tds}</tr>")
    return (
        '<div class="judicial-table-wrap">'
        f'<table class="judicial-table"><thead><tr>{th_cells}</tr></thead>'
        f'<tbody>{"".join(body_rows)}</tbody></table>'
        "</div>"
    )


def get_judicial_css() -> str:
    """Return CSS implementing the Navy Blue, Ivory, and Muted Gold judicial theme."""
    p = PALETTE
    return f"""
    <style>
        /* Override Streamlit theme variables so widgets render light/judicial even under dark OS/browser defaults */
        :root {{
            color-scheme: light;
            --primary-color: {p["navy_deep"]};
            --background-color: {p["ivory_bg"]};
            --secondary-background-color: {p["ivory_card"]};
            --text-color: {p["ink_dark"]};
        }}

        /* Top toolbar header */
        header[data-testid="stHeader"] {{
            background-color: {p["ivory_bg"]} !important;
            border-bottom: 1px solid {p["ivory_border"]} !important;
        }}
        header[data-testid="stHeader"] button,
        header[data-testid="stHeader"] span {{
            color: {p["navy_deep"]} !important;
            background-color: transparent !important;
        }}
        header[data-testid="stHeader"] svg {{
            color: {p["navy_deep"]} !important;
        }}

        /* Global judicial surface */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {{
            background-color: {p["ivory_bg"]} !important;
            color: {p["ink_dark"]} !important;
            font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, sans-serif;
        }}

        /* Main-area readable text defaults */
        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        [data-testid="stMain"] label,
        [data-testid="stMain"] span:not(.badge):not(.verdict-seal) {{
            color: {p["ink_dark"]};
        }}

        /* Inline code inside main area (avoid dark terminal pills on ivory) */
        [data-testid="stMain"] code {{
            background-color: #EFE8D8 !important;
            color: {p["navy_deep"]} !important;
            border: 1px solid {p["ivory_border"]};
            padding: 0.1rem 0.35rem;
            border-radius: 4px;
            word-break: break-word;
        }}

        /* Sidebar styling (avoid wildcard * so selectboxes & inline code keep crisp contrast) */
        section[data-testid="stSidebar"] {{
            background-color: {p["navy_deep"]} !important;
            border-right: 2px solid {p["gold_muted"]};
            color: {p["ivory_bg"]};
        }}
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] small,
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {{
            color: {p["ivory_bg"]} !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stAlert"] {{
            background-color: #FFFFFF !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stAlert"] *,
        section[data-testid="stSidebar"] [data-testid="stAlert"] p {{
            color: {p["ink_dark"]} !important;
        }}
        section[data-testid="stSidebar"] code {{
            background-color: {p["navy_mid"]} !important;
            color: {p["gold_light"]} !important;
            border: 1px solid {p["gold_muted"]};
            padding: 0.08rem 0.3rem;
            border-radius: 4px;
        }}
        section[data-testid="stSidebar"] .stSelectbox label,
        section[data-testid="stSidebar"] .stSelectbox label p,
        section[data-testid="stSidebar"] .stRadio label,
        section[data-testid="stSidebar"] .stRadio label p,
        section[data-testid="stSidebar"] .stCheckbox label,
        section[data-testid="stSidebar"] .stCheckbox label p,
        section[data-testid="stSidebar"] [data-testid="stFileUploader"] label,
        section[data-testid="stSidebar"] [data-testid="stFileUploader"] label p {{
            color: {p["gold_light"]} !important;
            font-weight: 600;
        }}
        section[data-testid="stSidebar"] [data-baseweb="select"] > div,
        section[data-testid="stSidebar"] [data-baseweb="select"] > div > div {{
            background-color: #FFFFFF !important;
            border-color: {p["gold_muted"]} !important;
            color: {p["navy_deep"]} !important;
        }}
        section[data-testid="stSidebar"] [data-baseweb="select"] span,
        section[data-testid="stSidebar"] [data-baseweb="select"] div,
        section[data-testid="stSidebar"] [data-baseweb="select"] input,
        section[data-testid="stSidebar"] [data-baseweb="select"] svg {{
            color: {p["navy_deep"]} !important;
            fill: {p["navy_deep"]} !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
            background-color: {p["navy_mid"]} !important;
            border: 1px dashed {p["gold_muted"]} !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] span,
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small {{
            color: {p["ivory_bg"]} !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {{
            background-color: {p["navy_deep"]} !important;
            color: {p["gold_light"]} !important;
            border: 1px solid {p["gold_muted"]} !important;
        }}
        section[data-testid="stSidebar"] .stDownloadButton > button,
        section[data-testid="stSidebar"] .stDownloadButton > button * {{
            background-color: {p["navy_mid"]} !important;
            color: {p["gold_light"]} !important;
            border-color: {p["gold_muted"]} !important;
            font-weight: 600 !important;
        }}
        section[data-testid="stSidebar"] .stDownloadButton > button {{
            width: 100%;
            border: 1px solid {p["gold_muted"]} !important;
        }}
        section[data-testid="stSidebar"] .stButton > button,
        section[data-testid="stSidebar"] .stButton > button * {{
            background-color: {p["gold_muted"]} !important;
            color: {p["navy_deep"]} !important;
            border-color: {p["gold_light"]} !important;
            font-weight: 700 !important;
            letter-spacing: 0.03em;
        }}
        section[data-testid="stSidebar"] .stButton > button {{
            width: 100%;
            border: 1px solid {p["gold_light"]} !important;
        }}
        section[data-testid="stSidebar"] .stButton > button:hover,
        section[data-testid="stSidebar"] .stButton > button:hover *,
        section[data-testid="stSidebar"] .stButton > button:focus,
        section[data-testid="stSidebar"] .stButton > button:focus * {{
            background-color: {p["gold_light"]} !important;
            color: {p["navy_deep"]} !important;
        }}

        /* Headings (never override hero banner title) */
        [data-testid="stMain"] h1:not(.tribunal-banner-title),
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3 {{
            font-family: Georgia, "Times New Roman", serif !important;
            color: {p["navy_deep"]} !important;
        }}

        /* Header seal banner */
        .tribunal-banner {{
            background: linear-gradient(135deg, {p["navy_deep"]} 0%, {p["navy_mid"]} 100%);
            color: {p["ivory_bg"]};
            border-bottom: 3px solid {p["gold_muted"]};
            border-radius: 8px;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 2px 8px rgba(15, 30, 54, 0.14);
        }}
        .tribunal-banner-kicker {{
            color: {p["gold_light"]} !important;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            margin-bottom: 0.25rem;
        }}
        .tribunal-banner .tribunal-banner-title,
        [data-testid="stMain"] .tribunal-banner .tribunal-banner-title {{
            font-family: Georgia, "Times New Roman", serif !important;
            font-size: 1.65rem !important;
            font-weight: 700 !important;
            line-height: 1.25 !important;
            color: {p["ivory_bg"]} !important;
            margin: 0 !important;
            padding: 0 !important;
        }}
        .tribunal-banner .tribunal-banner-sub,
        [data-testid="stMain"] .tribunal-banner .tribunal-banner-sub {{
            color: {p["ivory_card"]} !important;
            font-size: 0.92rem;
            margin-top: 0.35rem;
            opacity: 0.95;
        }}

        /* Metrics */
        [data-testid="stMetric"] {{
            background-color: #FFFFFF !important;
            border: 1px solid {p["ivory_border"]} !important;
            border-top: 3px solid {p["gold_muted"]} !important;
            border-radius: 6px;
            padding: 0.7rem 0.85rem !important;
            box-shadow: 0 1px 3px rgba(15, 30, 54, 0.05);
        }}
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] *,
        [data-testid="stMetricLabel"] p {{
            color: {p["navy_muted"]} !important;
            font-weight: 700 !important;
            font-size: 0.74rem !important;
            white-space: normal !important;
            overflow-wrap: normal !important;
            word-break: normal !important;
            overflow: visible !important;
            text-overflow: clip !important;
        }}
        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] *,
        [data-testid="stMetricValue"] > div {{
            color: {p["navy_deep"]} !important;
            font-family: Georgia, "Times New Roman", serif !important;
            font-size: 0.84rem !important;
            font-weight: 700 !important;
            white-space: normal !important;
            overflow-wrap: normal !important;
            word-break: normal !important;
            overflow: visible !important;
            text-overflow: clip !important;
        }}

        /* Alerts (warning, info, error, success) — readable dark ink on light tints */
        [data-testid="stAlert"] {{
            background-color: #FFFFFF !important;
            border: 1px solid {p["ivory_border"]} !important;
            border-left: 4px solid {p["navy_deep"]} !important;
        }}
        [data-testid="stAlert"] *,
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] strong,
        [data-testid="stAlert"] code {{
            color: {p["ink_dark"]} !important;
        }}
        [data-testid="stNotification"],
        div[role="alert"] {{
            color: {p["ink_dark"]} !important;
        }}

        /* Main-area Radio / Checkbox / Expanders */
        [data-testid="stMain"] [data-testid="stRadio"] label,
        [data-testid="stMain"] [data-testid="stRadio"] label p,
        [data-testid="stMain"] [data-testid="stRadio"] div[role="radiogroup"] p {{
            color: {p["navy_deep"]} !important;
            font-weight: 600 !important;
        }}
        [data-testid="stMain"] [data-testid="stExpander"] {{
            background-color: #FFFFFF !important;
            border: 1px solid {p["ivory_border"]} !important;
            border-radius: 6px;
        }}
        [data-testid="stMain"] [data-testid="stExpander"] summary,
        [data-testid="stMain"] [data-testid="stExpander"] summary * {{
            background-color: {p["ivory_card"]} !important;
            color: {p["navy_deep"]} !important;
            font-weight: 600;
        }}

        /* Main-area buttons & download buttons */
        [data-testid="stMain"] .stDownloadButton > button,
        [data-testid="stMain"] .stButton > button {{
            background-color: {p["navy_deep"]} !important;
            color: {p["ivory_bg"]} !important;
            border: 1px solid {p["gold_muted"]} !important;
            font-weight: 600 !important;
            min-height: 2.6rem;
        }}
        [data-testid="stMain"] .stDownloadButton > button *,
        [data-testid="stMain"] .stButton > button * {{
            color: {p["ivory_bg"]} !important;
        }}
        [data-testid="stMain"] .stDownloadButton > button:hover,
        [data-testid="stMain"] .stButton > button:hover {{
            background-color: {p["navy_mid"]} !important;
            border-color: {p["gold_light"]} !important;
        }}

        /* Judicial cards */
        .judicial-card {{
            background-color: #FFFFFF;
            border: 1px solid {p["ivory_border"]};
            border-left: 4px solid {p["navy_deep"]};
            border-radius: 6px;
            padding: 1rem 1.2rem;
            margin-bottom: 0.9rem;
            box-shadow: 0 1px 3px rgba(15, 30, 54, 0.06);
            color: {p["ink_dark"]};
        }}
        .judicial-card-gold {{
            background-color: {p["ivory_card"]};
            border: 1px solid {p["gold_muted"]};
            border-left: 4px solid {p["gold_muted"]};
            border-radius: 6px;
            padding: 1rem 1.2rem;
            margin-bottom: 0.9rem;
            color: {p["ink_dark"]};
        }}
        .judicial-label {{
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: {p["navy_muted"]} !important;
            margin-bottom: 0.25rem;
        }}

        /* Judicial tables */
        .judicial-table-wrap {{
            overflow-x: auto;
            margin-bottom: 1rem;
            border: 1px solid {p["ivory_border"]};
            border-radius: 6px;
            background: #FFFFFF;
        }}
        table.judicial-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.9rem;
            color: {p["ink_dark"]};
        }}
        table.judicial-table thead th {{
            background-color: {p["navy_deep"]};
            color: {p["gold_light"]} !important;
            text-align: left;
            padding: 0.6rem 0.75rem;
            font-weight: 700;
            border-bottom: 2px solid {p["gold_muted"]};
        }}
        table.judicial-table tbody td {{
            padding: 0.55rem 0.75rem;
            border-bottom: 1px solid {p["ivory_border"]};
            color: {p["ink_dark"]};
            vertical-align: top;
        }}
        table.judicial-table tbody tr:nth-child(even) {{
            background-color: {p["ivory_bg"]};
        }}

        /* Badges */
        .badge {{
            display: inline-block;
            padding: 0.18rem 0.55rem;
            border-radius: 4px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            margin-right: 0.35rem;
        }}
        .badge-valid {{
            background-color: {p["status_valid_bg"]};
            color: {p["status_valid"]} !important;
            border: 1px solid #B7DFC3;
        }}
        .badge-warn {{
            background-color: {p["status_warn_bg"]};
            color: {p["status_warn"]} !important;
            border: 1px solid #EED08A;
        }}
        .badge-fail {{
            background-color: {p["status_fail_bg"]};
            color: {p["status_fail"]} !important;
            border: 1px solid #E8B4B4;
        }}
        .badge-navy {{
            background-color: {p["navy_deep"]};
            color: {p["gold_light"]} !important;
            border: 1px solid {p["gold_muted"]};
        }}
        .badge-gold {{
            background-color: {p["gold_light"]};
            color: {p["navy_deep"]} !important;
            border: 1px solid {p["gold_muted"]};
        }}

        /* Verdict seals */
        .verdict-seal {{
            font-family: Georgia, "Times New Roman", serif;
            font-size: 1.05rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            padding: 0.5rem 0.85rem;
            border-radius: 6px;
            display: inline-block;
            margin: 0.4rem 0;
        }}
        .verdict-justified {{
            background-color: {p["status_valid_bg"]};
            color: {p["status_valid"]} !important;
            border: 2px solid {p["status_valid"]};
        }}
        .verdict-not-justified {{
            background-color: {p["status_fail_bg"]};
            color: {p["status_fail"]} !important;
            border: 2px solid {p["status_fail"]};
        }}
        .verdict-failed {{
            background-color: {p["status_fail_bg"]};
            color: {p["status_fail"]} !important;
            border: 2px dashed {p["status_fail"]};
        }}

        /* Side-by-side judge panel header */
        .judge-col-header {{
            background-color: {p["navy_deep"]};
            color: {p["ivory_bg"]} !important;
            border-bottom: 3px solid {p["gold_muted"]};
            border-radius: 6px 6px 0 0;
            padding: 0.75rem 0.9rem;
            margin-bottom: 0.65rem;
        }}
        .judge-col-header .judge-col-title {{
            font-family: Georgia, "Times New Roman", serif;
            font-size: 1.05rem;
            font-weight: 700;
            color: {p["ivory_bg"]} !important;
        }}
        .judge-col-header .judge-col-sub {{
            font-size: 0.78rem;
            color: {p["gold_light"]} !important;
            margin-top: 0.15rem;
        }}

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.4rem;
            border-bottom: 2px solid {p["ivory_border"]};
        }}
        .stTabs [data-baseweb="tab"] {{
            background-color: {p["ivory_card"]} !important;
            color: {p["navy_deep"]} !important;
            border: 1px solid {p["ivory_border"]} !important;
            border-radius: 6px 6px 0 0;
            padding: 0.45rem 0.9rem;
            font-weight: 600;
        }}
        .stTabs [data-baseweb="tab"] p,
        .stTabs [data-baseweb="tab"] span {{
            color: {p["navy_deep"]} !important;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {p["navy_deep"]} !important;
            color: {p["gold_light"]} !important;
            border-bottom: 3px solid {p["gold_muted"]} !important;
        }}
        .stTabs [aria-selected="true"] p,
        .stTabs [aria-selected="true"] span {{
            color: {p["gold_light"]} !important;
        }}
    </style>
    """


def status_badge_html(label: str, variant: str = "navy") -> str:
    """Return a safe HTML badge span."""
    cls = {
        "valid": "badge-valid",
        "warn": "badge-warn",
        "fail": "badge-fail",
        "navy": "badge-navy",
        "gold": "badge-gold",
    }.get(variant, "badge-navy")
    return f'<span class="badge {cls}">{safe_text(label)}</span>'
