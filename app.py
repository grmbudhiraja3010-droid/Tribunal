"""Tribunal: one case, two participant configurations, four review sections."""
import hmac
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import uuid

import streamlit as st

from src.config import Settings
from src.evidence import ROLES, accept_charge_sheet, evidence_map, profile
from ui import data_service as service
from ui.asset_loader import load_asset_pack
from ui.guide import how_to_use
from ui.historical import load_deployment_snapshot
from ui.pages.review import arguments, judgments, audit, copy, evaluation_summary, GUIDANCE
from ui.safety import (DEPLOYMENT_SOURCE, LiveConfigurationError, download, ensure_safe, execution_slot,
                       export_snapshot, hosted, hosted_live_settings, live_unavailable_reason, uploaded_json)
from ui.theme import get_judicial_css, safe_text

PAGES = ('The case', 'Arguments', 'Judgments', 'Evaluation and audit')
DEMO = 'Offline demonstration'
LIVE = 'Live execution'


def result_label(started_at, version, mode, execution_state, *, historical=False):
    date = 'Date unavailable'
    if isinstance(started_at, str):
        try:
            timestamp = datetime.fromisoformat(started_at)
            if timestamp.tzinfo is not None:
                date = timestamp.astimezone(timezone.utc).strftime('%d %b %Y, %H:%M:%S UTC')
        except ValueError:
            pass
    return ' · '.join((
        date, {'v1': 'Version 1', 'v2': 'Version 2'}.get(version, 'Version unavailable'),
        {'live': 'Previous AI run' if historical else 'Fresh live execution', 'mock': DEMO}.get(mode, 'Mode unavailable'),
        {'COMPLETED': 'Completed', 'PARTIAL_FAILURE': 'Partially completed',
         'FAILED': 'Failed', 'PENDING': 'Unfinished', 'RUNNING': 'Unfinished'}.get(execution_state, 'Status unavailable'),
    ))


def gate():
    if not hosted():
        if st.get_option('server.address') not in ('127.0.0.1', 'localhost', '::1'):
            st.error('External connections require hosted access controls. Check the server configuration.')
            st.stop()
        return
    secret = os.environ.get('TRIBUNAL_ACCESS_CODE', '')
    if not secret:
        st.error('Hosted access is disabled. Ask the administrator to configure course access.')
        st.stop()
    if not st.session_state.get('access_granted'):
        st.title('Tribunal')
        st.write('Private course review · Enter your course access code to examine the case.')
        with st.form('access', clear_on_submit=True):
            code = st.text_input('Course access code', type='password')
            if st.form_submit_button('Enter Tribunal'):
                if hmac.compare_digest(code.encode(), secret.encode()):
                    st.session_state.access_granted = True
                    st.rerun()
                st.error('Invalid access code.')
        st.stop()
    if 'private_run_root' not in st.session_state:
        parent = Path(os.getenv('RUNS_DIR') or tempfile.gettempdir())
        st.session_state.private_run_root = parent / uuid.uuid4().hex


def setup():
    st.subheader('Start a new tribunal')
    st.caption('These controls configure your next run. Reviewers can generate a fresh AI panel with '
               '**Live execution**, or use the free **Explore offline demonstration**.')
    valid, sheet = True, None
    source = st.radio('Charge sheet', ['Use the included charge sheet', 'Upload a charge sheet'],
                      label_visibility='collapsed')
    if source == 'Upload a charge sheet':
        download(label='Download charge sheet (.json)', data=json.dumps(service.get_charge_sheet_template(), ensure_ascii=False, indent=2),
                 file_name='charge_sheet_template.json', mime='application/json')
        # Enforce extension, byte limit and parsing in uploaded_json. Streamlit's
        # extension deserializer can throw before the script can present recovery.
        file = st.file_uploader('Charge sheet · JSON up to 64 KB', key='charge_sheet_uploader')
        valid = False
        if file is not None:
            try:
                sheet = uploaded_json(file, charge=True)
                valid, msg, _ = service.validate_charge_sheet_input(sheet)
                (st.success if valid else st.error)('Charge sheet accepted.' if valid else msg)
            except (ValueError, RecursionError):
                st.error('Choose the original JSON template, up to 64 KB. Check for duplicate keys or invalid text.')
        else:
            st.caption('Download and upload the unchanged charge sheet to continue.')
    version = st.selectbox('Tribunal version', ('v1', 'v2'), key='tribunal_version',
                           format_func=lambda v: 'V1 · One shared model' if v == 'v1' else 'V2 · Seven distinct models')
    unavailable = live_unavailable_reason()
    mode = st.selectbox('How to run', (DEMO, LIVE)) if unavailable is None else DEMO
    if unavailable:
        st.caption('Live execution is unavailable. You can still view previous AI results or explore the offline demonstration.')
        with st.expander('Live setup diagnostics'):
            st.write(unavailable)
    live = mode == LIVE
    semantic = live
    if live and not hosted():
        with st.expander('Advanced: review settings'):
            semantic = st.checkbox('Enable independent model review', value=True)
    if live:
        try:
            settings = (hosted_live_settings(version) if hosted() else
                        Settings(mode='live', semantic_review=semantic, version=version))
            if settings.max_cost_usd > .50:
                raise ValueError('Limit')
            st.warning(f'New paid run · local spending limit USD {settings.max_cost_usd:.2f}. Provider billing may differ.')
        except LiveConfigurationError as exc:
            valid = False
            st.error(str(exc))
        except (OSError, ValueError):
            valid = False
            st.error('Live configuration unavailable. Check the server key, assigned models and spending limit (up to USD 0.50).')
    else:
        st.caption('Offline uses fixed examples to demonstrate the workflow. No model calls or charges.')
    ready = service.is_backend_available()
    if not ready:
        st.error('Execution is unavailable. Ask the administrator to check the installation.')
    state = st.session_state
    disabled = not valid or not ready or state.is_running_tribunal
    confirmed, code = True, ''
    action = 'Run Tribunal' if live else 'Explore offline demonstration'
    if live and hosted():
        with st.form(f'paid_{version}_{state.epoch}', clear_on_submit=True, enter_to_submit=False):
            code = st.text_input('Instructor access code', type='password')
            confirmed = st.checkbox('I authorize this paid run')
            clicked = st.form_submit_button(action, type='primary', width='stretch', disabled=disabled)
    else:
        if live:
            suffix = f'_{state.epoch}' if state.epoch else ''
            confirmed = st.checkbox('I authorize this paid run', key=f'confirm_{version}_{semantic}{suffix}')
        clicked = st.button(action, type='primary', width='stretch', key=f'run_{state.epoch}', disabled=disabled)
    if disabled or not clicked:
        return False
    if not confirmed:
        st.session_state.run_notice = 'Live execution blocked. Confirm the paid request first.'
        st.error(st.session_state.run_notice)
        return False
    state.epoch += 1
    state.is_running_tribunal = True
    target = 'live' if live else 'mock'
    state.run_data = service.make_failed_run_payload(target, 'Execution interrupted. Check receipts before trying again.')
    state.run_source_label = 'New execution'
    state.active_attempt = {'version': version, 'started_at': datetime.now(timezone.utc).isoformat()}
    state.run_notice = ''
    bar = st.progress(0, 'Checking the record and seven profiles…')

    def progress(states):
        done = sum(v in ('COMPLETED', 'FAILED', 'SKIPPED') for v in states.values())
        phase = 'Advocates' if all(states[r] == 'PENDING' for r in ('kant', 'mill', 'arendt')) else 'Judgments'
        bar.progress(done / 7, f'{phase} · {done} of 7 roles finished')

    try:
        with execution_slot(live, code, confirmed=confirmed, course_access=state.get('access_granted') is True):
            if live and hosted():
                bar.progress(0, 'Checking the shared key limit and account credits…')
            state.run_data, state.run_notice = service.try_run_backend_tribunal(
                mode=target, semantic_review=semantic, version=version, charge_sheet=sheet,
                runs_dir=state.get('private_run_root') if hosted() else None, progress=progress)
    except PermissionError as exc:
        state.run_data = service.make_failed_run_payload(target, str(exc))
    except Exception:
        state.run_data = service.make_failed_run_payload(target, 'Execution failed. Check configuration and receipts.')
    finally:
        state.is_running_tribunal = False
        state.run_source_label = 'Backend Run: ' + state.run_data['run_id']
        bar.empty()
    if live and state.run_data.get('execution_state') in ('COMPLETED', 'PARTIAL_FAILURE'):
        state.fresh_result = state.run_data
    return True


def select_result(data, source):
    state = st.session_state
    state.run_data = data
    state.run_source_label = source
    state.run_notice = ''
    state.active_attempt = {}


def open_previous(version):
    try:
        select_result(load_deployment_snapshot(version), DEPLOYMENT_SOURCE)
    except ValueError as exc:
        st.warning(str(exc))


def go_to_case():
    st.session_state.tribunal_page = PAGES[0]


def result_controls(*, toolbar=False):
    state = st.session_state
    fresh = state.get('fresh_result')
    source = f"Backend Run: {fresh['run_id']}" if fresh else None
    if toolbar:
        columns = st.columns(4 if fresh is not None else 3)
    else:
        st.subheader('View Previous AI Results')
        st.caption('Open an earlier genuine AI panel. Viewing it uses no credits.')
        columns = [st, st]
    for index, (version, panel) in enumerate((('v1', 'Single-model Tribunal'), ('v2', 'Seven-model Tribunal'))):
        label = f'View {version.upper()} Results'
        if not toolbar:
            label += ' — ' + panel
        if columns[index].button(label, width='stretch', key=f'previous_{version}'):
            open_previous(version)
    if toolbar:
        columns[2].button('Start New Tribunal', width='stretch', on_click=go_to_case)
    if fresh is not None and (columns[3] if toolbar else st).button(
            'Return to Fresh Result', width='stretch', disabled=state.run_source_label == source):
        select_result(fresh, source)


def inspect_files():
    selected = None
    with st.expander('Review previous results'):
        st.write('Open a saved result without starting a new run. A file can show earlier work but cannot prove where it came from.')
        if not hosted():
            excluded, summaries = [], {}
            files = service.discover_run_files(finalized_only=True, excluded=excluded, summaries=summaries)
            if files:
                path = st.selectbox('Saved on this computer', files,
                                    format_func=lambda f: result_label(*summaries[f], historical=True))
                if st.button('Load Selected Run'):
                    try:
                        selected = service.load_json_file(path)
                        label = 'Saved Run: ' + path.parent.name
                    except (ValueError, OSError):
                        st.error('The saved bundle is unavailable. Active view unchanged.')
            if excluded:
                with st.expander('Advanced: unreadable bundles'):
                    st.warning(f'{len(excluded)} incomplete or unreadable run bundles could not be opened. Ask the administrator to inspect them.')
        file = st.file_uploader('Stored result · JSON up to 2 MB', key='result_file_uploader')
        if file is not None and st.button('Inspect Uploaded Result'):
            try:
                selected = uploaded_json(file)
                label = 'Inspected Result: uploaded file'
                if not isinstance(selected, dict):
                    raise ValueError
            except (ValueError, RecursionError):
                selected = None
                st.error('Invalid result file. Check its size, JSON syntax and duplicate keys. Active view unchanged.')
        with st.expander('Advanced: example file format'):
            if st.button('Inspect Example Schema'):
                selected = service.load_example_run()
                label = 'Illustrative example'
        if selected is not None:
            try:
                if not service.validate_result_input(selected)[0]:
                    raise ValueError
                ensure_safe(export_snapshot(selected))
                select_result(selected, label)
            except (ValueError, TypeError, RecursionError):
                st.error('Choose a consistent result.json without private content. Submit charge sheets under The case. Active view unchanged.')


def active():
    state = st.session_state
    data = state.run_data
    valid, reason = service.validate_result_input(data)
    if not valid:
        data = state.run_data = service.make_failed_run_payload('mock', reason)
    if data['run_id'] == 'example-not-a-real-run':
        if state.run_source_label:
            st.info('Illustrative schema only. No agents were executed.')
        return None
    if data.get('execution_state') in ('PENDING', 'RUNNING'):
        st.warning('Unfinished record · No final submissions are available. Check the original execution.')
        return None
    try:
        ensure_safe(export_snapshot(data))
    except ValueError:
        st.error('Content withheld for privacy. Review the original file privately.')
        return None
    inspected = state.run_source_label.startswith(('Inspected Result:', 'Saved Run:'))
    previous = state.run_source_label == DEPLOYMENT_SOURCE
    if inspected:
        st.info('UNVERIFIED RESULT FILE · Historical inspection. Mode and origin are unauthenticated.')
    if previous:
        st.info('Previous genuine AI run · Deployment snapshot checksum verified. Viewing uses no credits. The checksum verifies the configured file; it does not independently prove origin.')
    attempt = state.get('active_attempt', {})
    audit_meta = data['audit']
    label = result_label(audit_meta.get('started_at') or attempt.get('started_at'),
                         audit_meta.get('version') or attempt.get('version'),
                         data['mode'], data.get('execution_state'), historical=inspected or previous)
    st.caption(f'Displayed run · {label} · Evaluation: {evaluation_summary(data)}')
    if data.get('status') != 'completed':
        prefix = 'Partial failure' if data.get('judges') else 'Execution failed'
        # A file's claimed error is untrusted text, never render embedded Markdown.
        st.error(prefix if inspected else f"{prefix} · {data.get('error') or 'No complete panel available.'}")
        if inspected:
            with st.expander('Advanced: original failure message'):
                copy(data.get('error') or 'No complete panel available.')
        issues = {i['code'] for rec in data.get('validations', {}).values() for i in rec['issues']}
        for issue in sorted(issues & GUIDANCE.keys()):
            st.write(GUIDANCE[issue])
        st.write('Open Evaluation and audit for details. Preserve available reports. A new run starts from the beginning.')
    elif not (inspected or previous):
        if data['mode'] == 'mock':
            st.info('Offline demonstration complete · Fixed example outputs. No live models were used.')
        else:
            st.success('Live execution complete. Review the evidence and each independent judgment.')
    return data


def main():
    st.set_page_config(page_title='Tribunal · TRB-JS-001', layout='wide', initial_sidebar_state='collapsed')
    st.markdown(get_judicial_css(), unsafe_allow_html=True)
    gate()
    st.markdown("""<div class="mast"><span class="wordmark"><svg aria-hidden="true" width="37" height="36"
    viewBox="0 0 40 40" fill="none" stroke="#896922" stroke-width="1.8" stroke-linejoin="round">
    <path d="M20 3v31M5 11l15-3 15 3M10 10l-7 13h14L10 10M30 10l-7 13h14L30 10M3 23q7 9 14 0M23 23q7 9 14 0M11 34h18"/>
    </svg>Tribunal</span><small>Case &nbsp; TRB-JS-001</small></div>""", unsafe_allow_html=True)
    try:
        case = accept_charge_sheet()
        for role in ROLES:
            profile(role)
        pack = load_asset_pack()
    except (ValueError, TypeError, KeyError, OSError, IndexError, AttributeError):
        st.title('Case materials unavailable')
        st.write('Tribunal compares four arguments and three independent judgments. Execution requires the authorized course pack.')
        st.info('Ask the course administrator to provision the ten private files and verify the profiles. See the asset distribution guide.')
        st.stop()
    state = st.session_state
    if 'run_data' not in state:
        state.run_data = service.load_example_run()
    state.setdefault('run_source_label', '')
    state.setdefault('run_notice', '')
    state.setdefault('epoch', 0)
    state.setdefault('is_running_tribunal', False)
    with st.container(key='nav'):
        page = st.radio('Navigation', PAGES, horizontal=True, label_visibility='collapsed', key='tribunal_page')
    display = st.empty()
    if page == PAGES[0]:
        how_to_use()
        with st.container(key='intro'):
            left, right = st.columns([1.32, 1], gap='large')
            with left:
                question, _, context = pack.case_fields['Question'].partition('?')
                st.markdown(f'<div class="kicker">The decision</div><h1 class="question">{safe_text(question)}?</h1>'
                            f'<div class="deck">{safe_text(context.strip())}</div>', unsafe_allow_html=True)
                copy(pack.case_fields['What happened'])
                st.write('Read four arguments, then compare three independent judgments. The final assessment belongs to you.')
            with right, st.container(key='setup'):
                result_controls()
                if setup():
                    st.rerun()
    else:
        result_controls(toolbar=True)
    inspect_files()
    if page == PAGES[0]:
        with st.expander('Agreed evidence · F11–F18'):
            st.write('The agreed record establishes the facts below. Inferences can explain what might follow, but uncertainty remains.')
            limits = evidence_map(case)
            for key, text in pack.facts.items():
                copy(f'**{key}**  {text}')
                st.caption(f"Does not establish: {limits[key]['does_not_establish']}.")
        with st.expander('Open questions and evidence rules'):
            for item in [*pack.open_questions, *pack.evidence_rules]:
                copy(f'{item.number}. {item.text}')
            st.caption('This build has no additional verified episode records.')
    with display.container():
        data = active()
        if data and page == PAGES[0]:
            with st.expander('Current execution summary'):
                st.metric('Independent Judges', f"{len(data['judges'])} / 3")
                st.write(f"{len(data['advocates'])} accepted advocates. Open Arguments or Judgments to inspect their submissions.")
        elif data:
            {PAGES[1]: arguments, PAGES[2]: judgments, PAGES[3]: audit}[page](data, pack)
        elif page != PAGES[0]:
            st.info('Open a previous AI result, start a demonstration from The case, or open a file under Review previous results.')


if __name__ == '__main__':
    main()
