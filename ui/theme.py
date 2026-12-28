"""Presentation helpers. Only fixed markup and escaped values enter HTML."""
import html


def safe_text(value):
    return html.escape(str(getattr(value, 'value', value) if value is not None else ''), quote=True)


def render_judicial_table_html(headers, rows):
    head = ''.join(f'<th>{safe_text(h)}</th>' for h in headers)
    body = ''.join('<tr>' + ''.join(f'<td>{safe_text(v)}</td>' for v in row) + '</tr>' for row in rows)
    return f'<table class="judicial-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def get_judicial_css():
    return """<style>
    :root {--ink:#0F1E36;--paper:#FAF7F0;--gold:#B59449;--rule:#D8D1C1}
    .stApp {background:var(--paper);color:var(--ink)}
    [data-testid=stHeader] {background:transparent;height:2rem}
    .stMainBlockContainer {max-width:1240px;padding:2.3rem 3rem 5rem}
    h1,h2,h3,.wordmark,.question {font-family:Georgia,'Times New Roman',serif!important;
        font-weight:500!important;color:var(--ink);letter-spacing:-.025em;line-height:1.16}
    .mast {display:flex;justify-content:space-between;align-items:center;gap:1rem;
       border-bottom:2px solid var(--gold);padding-bottom:1rem}
    .wordmark {font-size:2rem;letter-spacing:-.045em}
    .mast svg {vertical-align:middle;margin-right:10px}
    .kicker,.mast small {font:700 .82rem/1.5 sans-serif;letter-spacing:.12em;color:#775B23;text-transform:uppercase}
    .question {font-size:clamp(2rem,3.6vw,3.15rem);max-width:26ch;margin:12px 0 16px}
    .deck {font:1.1rem/1.55 Georgia,serif;color:#374A63;max-width:59ch}
    .bodycopy {white-space:pre-line;font-size:1rem;line-height:1.62;color:#223550;overflow-wrap:anywhere}
    .verdict-seal {background:#E8EEF4;color:var(--ink);padding:.7rem .8rem;font-weight:700;
       border-left:3px solid var(--gold);letter-spacing:.03em}
    @media(min-width:931px){.st-key-panel h3 {min-height:4.8rem;font-size:1.6rem!important}}
    .unavailable {color:#7E241D;background:#FFF0E9;border-color:#A2392B}
    .st-key-nav [role=radiogroup] {display:flex;gap:.4rem 2rem;border-bottom:1px solid var(--rule)}
    .st-key-nav label {margin:0!important;padding:.6rem 0 .8rem;cursor:pointer;border-bottom:3px solid transparent}
    .st-key-nav label>div:first-child {position:absolute;opacity:0;width:1px}
    .st-key-nav label:has(input:checked) {border-color:var(--gold)}
    .st-key-nav label p {font-weight:600;font-size:1rem;color:#40536B}
    .st-key-nav label:has(input:checked) p {color:var(--ink)}
    .st-key-nav label:has(input:focus-visible),button:focus-visible {outline:3px solid #946919;outline-offset:3px}
    [data-testid=stExpander] details,[data-testid=stVerticalBlockBorderWrapper] {border-color:var(--rule)}
    [data-testid=stExpander] summary {padding:.8rem}
    [data-testid=stCaptionContainer] p {font-size:.94rem;color:#4A596A}
    .st-key-setup,.st-key-judge_kant,.st-key-judge_mill,.st-key-judge_arendt {
        background:#FFFEFA;border-radius:10px;border:1px solid var(--rule);padding:1.3rem!important}
    [data-testid=stButton] button[kind=primary] {min-height:3rem;background:#15365C;font-weight:600}
    [data-testid=stButton] button[kind=primary]:hover {background:#244B76}
    .judicial-table {table-layout:fixed;width:100%;border-collapse:collapse;font-size:.94rem}
    .judicial-table th,.judicial-table td {text-align:left;overflow-wrap:anywhere;vertical-align:top;
       padding:.65rem;border-bottom:1px solid var(--rule)}
    .judicial-table th {background:#EDE9DE}
    .stMarkdown p,code,[data-testid=stColumn] {overflow-wrap:anywhere;min-width:0}
    @media(max-width:930px){
      .stMainBlockContainer {padding:2.2rem 1.25rem 4rem}
      .st-key-nav [role=radiogroup] {gap:.25rem 1.2rem}
      .st-key-panel [data-testid=stHorizontalBlock],.st-key-intro [data-testid=stHorizontalBlock] {flex-wrap:wrap}
      .st-key-panel [data-testid=stColumn],.st-key-intro [data-testid=stColumn] {flex:1 1 100%!important;width:100%!important}
    }
    @media(max-width:620px){
      .stMainBlockContainer {padding:2.2rem 1rem 4rem}
      .st-key-nav [role=radiogroup] {display:grid;grid-template-columns:1fr 1.35fr;gap:0 .5rem}
      .st-key-nav label p {font-size:.93rem}
      .mast small {font-size:.76rem;letter-spacing:.04em}
      .judicial-table th,.judicial-table td {padding:.4rem .2rem;font-size:.85rem}
      .wordmark {font-size:1.7rem}
    }
    </style>"""
