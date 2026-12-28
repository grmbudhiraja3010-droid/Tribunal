import json
from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from src.evidence import charge_sheet_template
from ui import data_service as ds
from ui.pages.review import status
from ui.safety import ensure_safe, execution_slot, export_snapshot, live_available


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv('RUNS_DIR', str(tmp_path))
    monkeypatch.setenv('PYTHON_DOTENV_DISABLED', '1')
    monkeypatch.delenv('OPENROUTER_API_KEY', raising=False)
    monkeypatch.delenv('TRIBUNAL_HOSTED', raising=False)
    return AppTest.from_file(str(Path('app.py').resolve()), default_timeout=25).run()


def action(app):
    return next(b for b in app.button if b.label == 'Run Tribunal')


def test_first_visit_and_charge_validation(app):
    assert not app.exception and not any('VERDICT:' in el.value for el in app.markdown)
    next(r for r in app.radio if r.label == 'Input Source').set_value('Upload Charge-Sheet JSON').run()
    assert action(app).disabled
    good = json.dumps(charge_sheet_template()).encode()
    for name, content in [('case.txt', good), ('case.json', b' '*65537), ('case.json', b'{'),
                          ('case.json', b'{"a":1,"a":2}'), ('result.json', json.dumps(ds.load_example_run()).encode())]:
        app.file_uploader(key='charge_sheet_uploader').set_value((name, content, 'application/json')).run()
        assert action(app).disabled and app.error and not app.exception
    app.file_uploader(key='charge_sheet_uploader').set_value(('case.json', good, 'application/json')).run()
    assert not action(app).disabled
    action(app).click().run()
    result = app.session_state['run_data']
    assert result['execution_state'] == 'COMPLETED'
    snapshot = export_snapshot(result)
    assert snapshot['audit']['run_directory'] == result['run_id']
    assert ds.validate_result_input(snapshot)[0]
    assert result['audit']['run_directory'] != result['run_id']
    with patch.object(ds, 'try_run_backend_tribunal') as run:
        for name in ('Judgments', 'Evaluation and audit', 'The case'):
            next(r for r in app.radio if r.label == 'Navigation').set_value(name).run()
            assert not app.exception
        run.assert_not_called()


def test_missing_live_settings_disable_execution(app):
    next(s for s in app.selectbox if s.label == 'Execution Mode').set_value('Backend Live (OpenRouter)').run()
    assert action(app).disabled and app.error


def test_one_use_paid_permit_and_concurrency(tmp_path, monkeypatch):
    permit = tmp_path / 'permit'
    monkeypatch.setenv('TRIBUNAL_HOSTED', '1')
    monkeypatch.setenv('TRIBUNAL_ALLOW_LIVE', '1')
    monkeypatch.setenv('TRIBUNAL_LIVE_PERMIT', str(permit))
    monkeypatch.setenv('TRIBUNAL_LIVE_CODE', 'synthetic-instructor-only')
    assert not live_available()
    permit.touch()
    assert live_available()
    with pytest.raises(PermissionError), execution_slot(True, 'incorrect'):
        pytest.fail()
    with execution_slot(True, 'synthetic-instructor-only'):
        assert not permit.exists()
        with pytest.raises(PermissionError), execution_slot(True, 'synthetic-instructor-only'):
            pytest.fail()
    with pytest.raises(PermissionError), execution_slot(True, 'synthetic-instructor-only'):
        pytest.fail()


@pytest.mark.parametrize('value', ['Bearer synthetic', 'https://example.org', r'C:\Users\somebody', '/home/somebody'])
def test_export_boundary(value):
    with pytest.raises(ValueError):
        ensure_safe({'audit': {}, 'error': value})
    with pytest.raises(ValueError):
        ensure_safe({'audit': {'usage': 'malformed'}})
    assert "'=1+1" in ds.build_validation_csv({'validations': {}, 'error': '=1+1'})


def test_evaluator_states_are_distinct():
    assert [status({'semantic_status': s}) for s in ('passed', 'failed', 'error', 'not_run')] == [
        'Accepted by reviewer', 'Rejected by reviewer', 'Evaluation unavailable', 'Unevaluated']
    assert status({'semantic_status': 'failed', 'issues': [{'code':'human_review_required'}]}) == 'Requires human review'


@pytest.mark.parametrize('issue,semantic,expected', [
    ('authentication_error', 'not_run', 'authorization'),
    ('request_budget_exhausted', 'not_run', 'reservations'),
    ('transport_error', 'not_run', 'timed out'),
    ('malformed_model_output', 'not_run', 'incomplete or invalid'),
    ('semantic_error', 'error', 'Review was unavailable'),
    ('human_review_required', 'failed', 'unresolved question'),
])
def test_terminal_failure_guidance(app, tmp_path, issue, semantic, expected):
    from tests.integration.test_result_integrity import execute
    data = execute(tmp_path, 'mill')
    data['mode'] = 'live'
    data['audit']['model'] = data['audit']['participant_models']['mill']
    rec = data['validations']['mill']
    rec['issues'][0]['code'] = issue
    rec['semantic_status'] = semantic
    app.session_state['run_data'] = data
    app.session_state['run_source_label'] = 'Inspected Result: synthetic.json'
    next(r for r in app.radio if r.label == 'Navigation').set_value('Judgments').run()
    assert not app.exception and any(expected in m.value for m in app.markdown)
    assert sum('VERDICT:' in m.value for m in app.markdown) == 2
    assert any('FAILED — NO VERDICT' in m.value for m in app.markdown)
    if issue in ('semantic_error', 'human_review_required'):
        assert any(status(rec) in c.value for c in app.caption)


def test_local_paid_cooldown_is_shared_across_sessions(monkeypatch):
    monkeypatch.setenv('TRIBUNAL_HOSTED', '0')
    monkeypatch.setattr('ui.safety._paid_available_at', 0)
    with execution_slot(True):
        pass
    with pytest.raises(PermissionError), execution_slot(True):
        pytest.fail()
