"""Tribunal: one case, two participant configurations, four review sections."""
import hmac
import json
import os
from pathlib import Path
import tempfile
import uuid

import streamlit as st

from src.config import Settings
from src.evidence import ROLES, accept_charge_sheet, profile
from ui import data_service as service
from ui.asset_loader import load_asset_pack
from ui.pages.review import arguments, judgments, audit, copy, GUIDANCE
from ui.safety import download, ensure_safe, execution_slot, export_snapshot, hosted, live_available, uploaded_json
from ui.theme import get_judicial_css, safe_text

PAGES = ('The case', 'Arguments', 'Judgments', 'Evaluation and audit')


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
    st.subheader('Start a tribunal')
    st.caption('Submit the agreed charge sheet for this case. No additional facts are accepted.')
    valid, sheet = True, None
    source = st.radio('Input Source', ['Bundled TRB-JS-001', 'Upload Charge-Sheet JSON'],
                      horizontal=True, label_visibility='collapsed')
    if source.startswith('Upload'):
        # Enforce extension, byte limit and parsing in uploaded_json. Streamlit's
        # extension deserializer can throw before the script can present recovery.
        file = st.file_uploader('Charge sheet · JSON up to 64 KB', key='charge_sheet_uploader')
        valid = False
        if file is not None:
            try:
                sheet = uploaded_json(file, charge=True)
                valid, msg, _ = service.validate_charge_sheet_input(sheet)
                (st.success if valid else st.error)(msg)
            except (ValueError, RecursionError):
                st.error('Choose the original JSON template, up to 64 KB. Check for duplicate keys or invalid text.')
    version = st.selectbox('Tribunal version', ('v1', 'v2'), key='tribunal_version',
                           format_func=lambda v: 'V1 · One shared model' if v == 'v1' else 'V2 · Seven distinct models')
    st.caption('V1 assigns one model to all seven roles. V2 assigns a different model to each role.')
    options = ['Backend Mock (Offline)']
    if live_available():
        options.append('Backend Live (OpenRouter)')
    mode = st.selectbox('Execution Mode', options)
    live = mode == 'Backend Live (OpenRouter)'
    semantic = False
    confirmed = True
    code = ''
    if live:
        semantic = st.checkbox('Enable independent model review', value=True)
        try:
            settings = Settings(mode='live', semantic_review=semantic, version=version)
            if settings.max_cost_usd > .50:
                raise ValueError('Limit')
            st.warning(f'Paid run · estimated limit USD {settings.max_cost_usd:.2f} · up to '
                       f'{settings.max_api_attempts} requests. Provider billing may differ.')
            if hosted():
                code = st.text_input('One-run instructor authorization', type='password',
                                     key=f'authorization_{st.session_state.epoch}')
            confirmed = st.checkbox('Confirm live OpenRouter API execution',
                                    key=f'confirm_{version}_{semantic}' + (f'_{st.session_state.epoch}' if st.session_state.epoch else ''))
        except (OSError, ValueError):
            valid = False
            st.error('Live configuration unavailable. Check the server key, assigned models and spending limit (up to USD 0.50).')
    else:
        st.caption('Offline uses fixed examples to demonstrate the workflow. No model calls or charges.')
    ready = service.is_backend_available()
    if not ready:
        st.error('Execution is unavailable. Ask the administrator to check the installation.')
    clicked = st.button('Run Tribunal', type='primary', width='stretch', key=f'run_{st.session_state.epoch}',
                        disabled=not valid or not ready or st.session_state.is_running_tribunal)
    if not clicked:
        return False
    if not confirmed:
        st.session_state.run_notice = 'Live execution blocked. Confirm the paid request first.'
        st.error(st.session_state.run_notice)
        return False
    state = st.session_state
    state.epoch += 1
    state.is_running_tribunal = True
    target = 'live' if live else 'mock'
    state.run_data = service.make_failed_run_payload(target, 'Execution interrupted. Check receipts before trying again.')
    state.run_source_label = 'New execution'
    state.run_notice = ''
    bar = st.progress(0, 'Checking the record and seven profiles…')

    def progress(states):
        done = sum(v in ('COMPLETED', 'FAILED', 'SKIPPED') for v in states.values())
        phase = 'Advocates' if all(states[r] == 'PENDING' for r in ('kant', 'mill', 'arendt')) else 'Judgments'
        bar.progress(done / 7, f'{phase} · {done} of 7 roles finished')

    try:
        with execution_slot(live, code):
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
    return True


def inspect_files(started):
    state = st.session_state
    selected = None
    with st.expander('Inspect a previous result'):
        st.write('Inspection makes no model calls. This is separate from charge-sheet submission.')
        if not hosted():
            excluded = []
            files = service.discover_run_files(finalized_only=True, excluded=excluded)
            if excluded:
                st.warning(f'{len(excluded)} incomplete or unreadable run folders excluded.')
            if files:
                choices = {f.parent.name: f for f in files}
                run_id = st.selectbox('Saved on this computer', list(choices))
                if st.button('Load Selected Run') and not started:
                    try:
                        selected = service.load_json_file(choices[run_id])
                        label = 'Saved Run: ' + run_id
                    except (ValueError, OSError):
                        st.error('The saved bundle is unavailable. Active view unchanged.')
        file = st.file_uploader('Stored result · JSON up to 2 MB', key='result_file_uploader')
        if st.button('Inspect Uploaded Result', disabled=file is None) and not started:
            try:
                selected = uploaded_json(file)
                label = 'Inspected Result: uploaded file'
                if not isinstance(selected, dict):
                    raise ValueError
            except (ValueError, RecursionError):
                selected = None
                st.error('Invalid result file. Check its size, JSON syntax and duplicate keys. Active view unchanged.')
        if st.button('Inspect Example Schema') and not started:
            selected = service.load_example_run()
            label = 'Illustrative example'
        if selected is not None:
            try:
                if not service.validate_result_input(selected)[0]:
                    raise ValueError
                ensure_safe(export_snapshot(selected))
                state.run_data = selected
                state.run_source_label = label
                state.run_notice = ''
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
    if inspected:
        st.info('UNVERIFIED RESULT FILE · Historical inspection. Mode and origin are unauthenticated.')
    version = {'v1': 'Version 1', 'v2': 'Version 2'}.get(data['audit'].get('version'), 'version unavailable')
    st.caption(f"Displayed run: {version} · {data['mode']} · {data['run_id']}")
    if data.get('status') != 'completed':
        prefix = 'Partial failure' if data.get('judges') else 'Execution failed'
        # A file's claimed error is untrusted text, never render embedded Markdown.
        st.error(prefix if inspected else f"{prefix} · {data.get('error') or 'No complete panel available.'}")
        if inspected:
            copy(data.get('error') or 'No complete panel available.')
        issues = {i['code'] for rec in data.get('validations', {}).values() for i in rec['issues']}
        for issue in sorted(issues & GUIDANCE.keys()):
            st.write(GUIDANCE[issue])
        st.write('Open Evaluation and audit for details. Preserve available reports. A new run starts from the beginning.')
    elif not inspected:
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
        accept_charge_sheet()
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
        page = st.radio('Navigation', PAGES, horizontal=True, label_visibility='collapsed')
    display = st.empty()
    if page == PAGES[0]:
        with st.container(key='intro'):
            left, right = st.columns([1.32, 1], gap='large')
            with left:
                question, _, context = pack.case_fields['Question'].partition('?')
                st.markdown(f'<div class="kicker">The decision</div><h1 class="question">{safe_text(question)}?</h1>'
                            f'<div class="deck">{safe_text(context.strip())}</div>', unsafe_allow_html=True)
                copy(pack.case_fields['What happened'])
                st.write('Read four arguments, then compare three independent judgments. The final assessment belongs to you.')
            with right, st.container(key='setup'):
                started = setup()
    else:
        with st.expander('Set up a new tribunal'):
            started = setup()
    if started:
        st.rerun()
    with st.expander('Charge-sheet template'):
        download(label='Download charge sheet (.json)', data=json.dumps(service.get_charge_sheet_template(), ensure_ascii=False, indent=2),
                 file_name='charge_sheet_template.json', mime='application/json')
    if page == PAGES[0]:
        with st.expander('Agreed evidence · F11–F18'):
            for key, text in pack.facts.items():
                copy(f'{key}  {text}')
        with st.expander('Open questions and evidence rules'):
            for item in [*pack.open_questions, *pack.evidence_rules]:
                copy(f'{item.number}. {item.text}')
            st.caption('This build has no additional verified episode records.')
    inspect_files(started)
    with display.container():
        data = active()
        if data and page == PAGES[0]:
            with st.expander('Current execution summary'):
                st.metric('Independent Judges', f"{len(data['judges'])} / 3")
                st.write(f"{len(data['advocates'])} accepted advocates. Open Arguments or Judgments to inspect their submissions.")
        elif data:
            {PAGES[1]: arguments, PAGES[2]: judgments, PAGES[3]: audit}[page](data, pack)
        elif page != PAGES[0]:
            st.info('No active execution. Start a tribunal from The case or inspect a saved result below.')


if __name__ == '__main__':
    main()
