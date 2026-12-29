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


def action(app, label='Explore offline demonstration'):
    return next(b for b in app.button if b.label == label)


def test_first_visit_and_charge_validation(app):
    assert not app.exception and not any('VERDICT:' in el.value for el in app.markdown)
    next(r for r in app.radio if r.label == 'Charge sheet').set_value('Upload a charge sheet').run()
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
    next(s for s in app.selectbox if s.label == 'How to run').set_value('Live execution').run()
    assert action(app, 'Run Tribunal').disabled and app.error


def test_previous_results_show_readable_choices_and_skip_experiments(app, tmp_path):
    (tmp_path / 'experimental-review').mkdir()
    broken = tmp_path / 'interrupted-run'
    broken.mkdir()
    (broken / 'manifest.json').write_text('{}', encoding='utf-8')
    action(app).click().run()
    run_id = app.session_state['run_data']['run_id']
    saved = next(s for s in app.selectbox if s.label == 'Saved on this computer')
    assert len(saved.options) == 1
    assert 'UTC · Version 1 · Offline demonstration · Completed' in saved.options[0]
    assert run_id not in saved.options[0]
    assert any('1 incomplete or unreadable run bundles' in w.value for w in app.warning)
    next(b for b in app.button if b.label == 'Load Selected Run').click().run()
    assert any('UNVERIFIED RESULT FILE' in note.value for note in app.info)


def test_one_use_paid_permit_and_concurrency(tmp_path, monkeypatch):
    from src.routing import DEFAULT_PANEL
    from ui import safety

    permit = tmp_path / 'permit'
    permit.touch()
    monkeypatch.setenv('TRIBUNAL_HOSTED', '1')
    monkeypatch.setenv('TRIBUNAL_ALLOW_LIVE', '1')
    monkeypatch.setenv('TRIBUNAL_LIVE_PERMIT', str(permit))
    monkeypatch.setenv('TRIBUNAL_LIVE_CODE', 'synthetic-instructor-only')
    assert not live_available()

    monkeypatch.delenv('TRIBUNAL_LIVE_PERMIT', raising=False)
    monkeypatch.delenv('TRIBUNAL_LIVE_CODE', raising=False)
    monkeypatch.setenv('PYTHON_DOTENV_DISABLED', '1')
    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic-key')
    monkeypatch.setenv('OPENROUTER_MODEL', DEFAULT_PANEL[0])
    monkeypatch.setenv('OPENROUTER_EVALUATOR_MODEL', safety.REVIEWER)
    monkeypatch.setenv('MAX_COST_USD', '.50')
    monkeypatch.setenv('MAX_CONCURRENCY', '3')
    monkeypatch.setenv('MAX_API_ATTEMPTS', '50')
    monkeypatch.setenv('MAX_OUTPUT_TOKENS', '4000')
    monkeypatch.setenv('MAX_REPAIRS', '2')
    monkeypatch.setenv('REQUEST_TIMEOUT_SECONDS', '90')
    monkeypatch.setenv('TRIBUNAL_LIVE_COOLDOWN_SECONDS', '10')
    monkeypatch.setattr(safety, '_paid_available_at', 0)
    assert live_available()
    with pytest.raises(PermissionError), execution_slot(True, confirmed=False):
        pytest.fail()
    with execution_slot(True, confirmed=True):
        with pytest.raises(PermissionError), execution_slot(True, confirmed=True):
            pytest.fail()
    with pytest.raises(PermissionError), execution_slot(True, confirmed=True):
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
    state = 'REVIEW UNAVAILABLE' if issue == 'semantic_error' else 'FAILED'
    assert any(f'{state} — NO VERDICT' in m.value for m in app.markdown)
    if issue in ('semantic_error', 'human_review_required'):
        assert any(status(rec) in c.value for c in app.caption)


def test_local_paid_cooldown_is_shared_across_sessions(monkeypatch):
    monkeypatch.setenv('TRIBUNAL_HOSTED', '0')
    monkeypatch.setattr('ui.safety._paid_available_at', 0)
    with execution_slot(True):
        pass
    with pytest.raises(PermissionError), execution_slot(True):
        pytest.fail()
