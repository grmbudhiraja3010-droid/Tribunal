import asyncio
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import httpx
from openai import APIConnectionError, AuthenticationError, PermissionDeniedError, APIStatusError
import pytest
from streamlit.testing.v1 import AppTest

from src.config import Settings
from src.evidence import ADVOCATES, JUDGES, profile
from src.evaluator import CHECKS
from src.mock import MockProvider
from src.orchestrator import run_tribunal
from src.routing import DEFAULT_PANEL, assign_models
from ui import safety
from ui.data_service import try_run_backend_tribunal
from ui.historical import load_deployment_snapshot


ACCESS = 'a-test-only-course-code-at-least-32-chars'
INSTRUCTOR = 'an-independent-test-instructor-credential'
API_KEY = 'synthetic-usage-key'
APP = str(Path('app.py').resolve())


@pytest.fixture
def host(tmp_path, monkeypatch):
    for name, value in {
        'TRIBUNAL_HOSTED': '1', 'TRIBUNAL_ALLOW_LIVE': '1', 'TRIBUNAL_ACCESS_CODE': ACCESS,
        'TRIBUNAL_INSTRUCTOR_CODE': INSTRUCTOR, 'TRIBUNAL_SECRET_DIR': str(tmp_path),
        'OPENROUTER_API_KEY': API_KEY, 'OPENROUTER_MODEL': DEFAULT_PANEL[0],
        'OPENROUTER_EVALUATOR_MODEL': safety.REVIEWER, 'MAX_COST_USD': '.50',
        'MAX_CONCURRENCY': '3', 'MAX_API_ATTEMPTS': '50', 'MAX_OUTPUT_TOKENS': '4000',
        'MAX_REPAIRS': '2', 'REQUEST_TIMEOUT_SECONDS': '90', 'TRIBUNAL_LIVE_COOLDOWN_SECONDS': '10',
        'RUNS_DIR': str(tmp_path / 'working'), 'PYTHON_DOTENV_DISABLED': '1',
    }.items():
        monkeypatch.setenv(name, value)
    for name in ('TRIBUNAL_LIVE_PERMIT', 'TRIBUNAL_LIVE_CODE', 'TRIBUNAL_V1_SHA256', 'TRIBUNAL_V2_SHA256',
                 'OPENROUTER_V2_MODELS', 'OPENROUTER_BASE_URL'):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(safety, '_paid_available_at', 0)
    # No test can contact the provider unless it replaces both outbound paths.
    credit = Mock(side_effect=PermissionError('Credit preflight blocked by test.'))
    sdk = Mock(side_effect=AssertionError('Unexpected provider creation'))
    monkeypatch.setattr('src.hosted_credit.require_credits', credit)
    monkeypatch.setattr('src.llm_client.AsyncOpenAI', sdk)
    return SimpleNamespace(directory=tmp_path, credit=credit, sdk=sdk)


def mount(directory, monkeypatch, version, data):
    payload = data if isinstance(data, bytes) else json.dumps(data).encode('utf-8')
    (directory / f'{version}-snapshot.json').write_bytes(payload)
    monkeypatch.setenv(f'TRIBUNAL_{version.upper()}_SHA256', hashlib.sha256(payload).hexdigest())


@pytest.fixture(scope='module')
def test_panels(tmp_path_factory):
    # Synthetic complete panels for validation only. Genuine outputs stay private.
    folder = tmp_path_factory.mktemp('synthetic-panels')
    results = {}
    for version in ('v1', 'v2'):
        mock = asyncio.run(run_tribunal(Settings(version=version, runs_dir=folder))).model_dump(mode='json')
        result = safety.export_snapshot(mock)
        result['mode'] = 'live'
        result['audit'].update(participant_models=assign_models(version, 'live', DEFAULT_PANEL[0], DEFAULT_PANEL),
                               model=DEFAULT_PANEL[0] if version == 'v1' else 'per-participant',
                               evaluator_model=safety.REVIEWER)
        for record in result['validations'].values():
            record['semantic_status'] = 'passed'
        results[version] = result
        if version == 'v1':
            results['mock'] = safety.export_snapshot(mock)
    return results


@pytest.mark.parametrize('defect', ['missing', 'json', 'hash', 'version', 'partial', 'fixture', 'unconfigured'])
def test_invalid_historical_snapshot_is_unavailable(host, monkeypatch, defect, test_panels):
    data = deepcopy(test_panels['v2' if defect == 'version' else 'v1'])
    if defect == 'partial':
        data['execution_state'] = 'PARTIAL_FAILURE'
        del data['judges']['arendt']
    if defect == 'fixture':
        data = deepcopy(test_panels['mock'])
        data['mode'] = 'live'
    mount(host.directory, monkeypatch, 'v1', b'{error' if defect == 'json' else data)
    if defect == 'missing':
        (host.directory / 'v1-snapshot.json').unlink()
    if defect == 'hash':
        monkeypatch.setenv('TRIBUNAL_V1_SHA256', '0' * 64)
    if defect == 'unconfigured':
        monkeypatch.delenv('TRIBUNAL_V1_SHA256')
    with pytest.raises(ValueError, match='unavailable') as caught:
        load_deployment_snapshot('v1')
    assert str(host.directory) not in str(caught.value)
    host.credit.assert_not_called()
    host.sdk.assert_not_called()


def button(app, label):
    return next(item for item in app.button if item.label == label)


def log_in():
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert [item.label for item in app.button] == ['Enter Tribunal']
    app.text_input[0].set_value(ACCESS)
    button(app, 'Enter Tribunal').click().run()
    assert not app.exception
    return app


def mode(app, value):
    next(item for item in app.selectbox if item.label == 'How to run').set_value(value).run()


def submit(app, *, code=INSTRUCTOR, confirm=True):
    next(item for item in app.text_input if item.label == 'Instructor access code').set_value(code)
    next(item for item in app.checkbox if item.label == 'I authorize this paid run').set_value(confirm)
    button(app, 'Run Tribunal').click().run()
    assert not app.exception
    return app.session_state['run_data']


def test_select_both_previous_panels_without_credits(host, monkeypatch, test_panels):
    for version in ('v1', 'v2'):
        mount(host.directory, monkeypatch, version, test_panels[version])
    first = log_in()
    first_root = first.session_state['private_run_root']
    button(first, 'View V1 Results — Single-model Tribunal').click().run()
    assert first.session_state['run_data'] == test_panels['v1']
    assert any('checksum verified' in note.value for note in first.info)
    assert not first_root.exists()
    second = log_in()
    assert second.session_state['private_run_root'] != first_root
    assert second.session_state['run_data']['run_id'] != test_panels['v1']['run_id']
    button(second, 'View V2 Results — Seven-model Tribunal').click().run()
    assert second.session_state['run_data'] == test_panels['v2']
    button(second, 'View V1 Results — Single-model Tribunal').click().run()
    assert second.session_state['run_data'] == test_panels['v1']
    host.credit.assert_not_called()
    host.sdk.assert_not_called()


@pytest.mark.parametrize('disabled', ['TRIBUNAL_ALLOW_LIVE', 'OPENROUTER_API_KEY'])
def test_unavailable_live_does_not_disable_demo_or_history(host, monkeypatch, disabled):
    monkeypatch.setenv(disabled, '0' if disabled == 'TRIBUNAL_ALLOW_LIVE' else '')
    app = log_in()
    assert not any(item.label == 'How to run' for item in app.selectbox)
    button(app, 'View V1 Results — Single-model Tribunal').click().run()
    assert any('previous AI result is unavailable' in item.value for item in app.warning)
    button(app, 'Explore offline demonstration').click().run()
    assert app.session_state['run_data']['mode'] == 'mock'
    host.credit.assert_not_called()
    host.sdk.assert_not_called()


def fake_sdk(host, *, error=None, rejected=None):
    host.credit.side_effect = None
    requests = []

    async def reply(**kw):
        body = json.loads(kw['messages'][1]['content'])
        schema = kw['response_format']['json_schema']['schema']
        review = 'submission' in body
        role = body['submission']['role_id'] if review else body['role_id']
        arguments = body.get('untrusted_advocate_submissions')
        assert body['role_profile'] == profile(role)
        if role in JUDGES:
            assert [item['role_id'] for item in arguments] == list(ADVOCATES)
        else:
            assert arguments is None
        requests.append((role, review, kw['model'], arguments))
        if role == error and not review:
            raise APIConnectionError(request=httpx.Request('POST', 'https://openrouter.ai/'))
        if rejected and not review:
            request = httpx.Request('POST', 'https://openrouter.ai/api/v1/chat/completions')
            cls = {401: AuthenticationError, 403: PermissionDeniedError}.get(rejected, APIStatusError)
            raise cls('private-response-marker', response=httpx.Response(rejected, request=request), body=None)
        output = ({'valid': True, 'issues': [], 'checks': {
            check: {'status': 'supported', 'observation': 'Offline test review.'} for check in CHECKS
        }} if review else await MockProvider().generate(role, [], schema))
        return SimpleNamespace(model=kw['model'], usage=SimpleNamespace(cost=.001, prompt_tokens=100, completion_tokens=100),
                               choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(output)))])

    host.sdk.side_effect = None
    host.sdk.return_value.chat.completions.create = reply
    host.sdk.return_value.close = AsyncMock()
    return requests


def test_authorized_mocked_v1_and_v2_with_fresh_confirmation(host, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(safety, 'monotonic', lambda: now[0])
    requests = fake_sdk(host)
    app = log_in()
    mode(app, 'Live execution')
    submit(app, confirm=False)
    host.credit.assert_not_called()
    denied = submit(app, code='incorrect')
    assert denied['execution_state'] == 'FAILED'
    host.sdk.assert_not_called()
    assert try_run_backend_tribunal('live', True)[0]['execution_state'] == 'FAILED'
    host.credit.assert_not_called()

    for version in ('v1', 'v2'):
        app.selectbox(key='tribunal_version').set_value(version).run()
        assert not next(item for item in app.checkbox if item.label == 'I authorize this paid run').value
        data = submit(app)
        assert data['mode'] == 'live' and data['execution_state'] == 'COMPLETED'
        assert data['audit']['version'] == version and data['audit']['usage']['requests'] == 14
        expected = assign_models(version, 'live', DEFAULT_PANEL[0], DEFAULT_PANEL)
        for role, review, routed, arguments in requests[-14:]:
            assert routed == (safety.REVIEWER if review else expected[role])
            if role in JUDGES:
                assert arguments == [data['advocates'][r] for r in ADVOCATES]
        assert not next(item for item in app.checkbox if item.label == 'I authorize this paid run').value
        assert not next(item for item in app.text_input if item.label == 'Instructor access code').value
        app.run()  # a rerun after submission never dispatches the previous form
        assert app.session_state['run_data']['run_id'] == data['run_id']
        now[0] += 11
    second = log_in()  # fresh browser session has no active result or previous authorization
    assert second.session_state['run_data']['run_id'] != data['run_id']
    assert host.credit.call_count == host.sdk.call_count == 2
    assert len(requests) == 28


def test_credit_denial_and_provider_failure_never_restore_historical_panel(host, monkeypatch, test_panels):
    monkeypatch.setattr(safety, 'monotonic', lambda: 100)
    mount(host.directory, monkeypatch, 'v1', test_panels['v1'])
    app = log_in()
    button(app, 'View V1 Results — Single-model Tribunal').click().run()
    mode(app, 'Live execution')
    host.credit.side_effect = PermissionError('Insufficient OpenRouter allowance for this run.')
    result = submit(app)
    assert result['execution_state'] == 'FAILED' and not result['judges']
    assert 'Insufficient OpenRouter' in result['error']
    host.sdk.assert_not_called()
    monkeypatch.setattr(safety, 'monotonic', lambda: 111)
    requests = fake_sdk(host, error='mill')
    result = submit(app)
    assert result['execution_state'] == 'PARTIAL_FAILURE' and 'mill' not in result['judges']
    assert sum(role == 'mill' for role, _, _, _ in requests) == 1
    assert result['validations']['mill']['issues'][0]['code'] == 'transport_error'
    assert result['audit']['usage']['cost_usd'] is None


def test_hosted_slot_is_single_use_and_serialized(host, monkeypatch):
    monkeypatch.setattr(safety, 'monotonic', lambda: 100)
    with safety.execution_slot(True, INSTRUCTOR, confirmed=True, course_access=True):
        safety.consume_hosted_start()
        with pytest.raises(PermissionError):
            safety.consume_hosted_start()
        with pytest.raises(PermissionError, match='in progress'):
            with safety.execution_slot(True, INSTRUCTOR, confirmed=True, course_access=True):
                pytest.fail('Concurrent execution started')
    with pytest.raises(PermissionError, match='cooldown'):
        with safety.execution_slot(True, INSTRUCTOR, confirmed=True, course_access=True):
            pytest.fail('Live cooldown bypassed')
    host.credit.assert_not_called()
    host.sdk.assert_not_called()


@pytest.mark.parametrize('http_code,issue', [(401, 'authentication_error'), (402, 'provider_credit_error'),
                                            (403, 'provider_permission_error')])
def test_provider_dispatch_failures_are_distinct_and_safe(host, http_code, issue):
    requests = fake_sdk(host, rejected=http_code)
    app = log_in()
    mode(app, 'Live execution')
    result = submit(app)
    issues = {item['code'] for record in result['validations'].values() for item in record['issues']}
    assert result['execution_state'] == 'FAILED' and issue in issues
    assert result['judges'] == {}
    assert len(requests) <= 3 and all(not review and role in ADVOCATES for role, review, _, _ in requests)
    assert 'private-response-marker' not in json.dumps(result)


def test_invalid_legacy_permit_and_hosted_session_are_distinct(host, monkeypatch):
    with pytest.raises(PermissionError, match='Course access is not active'):
        with safety.execution_slot(True, INSTRUCTOR, confirmed=True):
            pytest.fail('Unauthenticated session obtained a permit')
    with pytest.raises(PermissionError, match='fresh instructor authorization'):
        safety.consume_hosted_start()
    monkeypatch.delenv('TRIBUNAL_INSTRUCTOR_CODE')
    monkeypatch.setenv('TRIBUNAL_LIVE_PERMIT', str(host.directory / 'missing'))
    with pytest.raises(PermissionError, match='permit is missing, invalid or already used'):
        with safety.execution_slot(True, INSTRUCTOR, course_access=True, confirmed=True):
            pytest.fail('Invalid legacy permit was accepted')
    host.credit.assert_not_called()
    host.sdk.assert_not_called()


def test_results_toolbar_retains_tab_and_fresh_ai_result(host, monkeypatch, test_panels):
    for version in ('v1', 'v2'):
        mount(host.directory, monkeypatch, version, test_panels[version])
    calls = fake_sdk(host)
    app = log_in()
    button(app, 'Explore offline demonstration').click().run()
    assert any('Not evaluated — offline demonstration' in c.value for c in app.caption)
    mode(app, 'Live execution')
    fresh = submit(app)
    assert fresh['execution_state'] == 'COMPLETED'
    for page in ('Arguments', 'Judgments', 'Evaluation and audit'):
        app.radio(key='tribunal_page').set_value(page).run()
        assert not any(widget.label in ('Tribunal version', 'How to run') for widget in app.selectbox)
        for version in ('v1', 'v2'):
            button(app, f'View {version.upper()} Results').click().run()
            assert app.radio(key='tribunal_page').value == page
            assert app.session_state['run_data'] == test_panels[version]
            assert any('Previous AI run' in c.value and 'Accepted by reviewer' in c.value for c in app.caption)
            restore = button(app, 'Return to Fresh Result')
            assert not restore.disabled
            restore.click().run()
            assert app.radio(key='tribunal_page').value == page
            assert app.session_state['run_data']['run_id'] == fresh['run_id']
            assert any('Fresh live execution' in c.value for c in app.caption)
    button(app, 'Start New Tribunal').click().run()
    assert app.radio(key='tribunal_page').value == 'The case'
    assert app.selectbox(key='tribunal_version')
    assert app.session_state['run_data']['run_id'] == fresh['run_id']
    assert host.credit.call_count == 1 and len(calls) == 14
