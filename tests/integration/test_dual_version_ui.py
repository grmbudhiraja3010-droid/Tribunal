"""Exercise both versions in the same app without a provider connection."""
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from ui.asset_loader import load_asset_pack
from ui.data_service import build_markdown_dossier, build_role_markdown_report


def launch():
    app = AppTest.from_file(str(Path('app.py').resolve()), default_timeout=20).run()
    assert not app.exception
    return app


def execute(app, label='Explore offline demonstration'):
    next(b for b in app.button if b.label == label).click().run()
    assert not app.exception
    return app.session_state['run_data']


def test_switch_keeps_active_version_until_execution(tmp_path, monkeypatch):
    monkeypatch.setenv('RUNS_DIR', str(tmp_path))
    app = launch()
    first = execute(app)
    assert first['audit']['version'] == 'v1'
    app.selectbox(key='tribunal_version').set_value('v2').run()
    assert app.session_state['run_data']['run_id'] == first['run_id']
    assert any('Displayed run' in c.value and 'Version 1' in c.value for c in app.caption)
    second = execute(app)
    assert second['execution_state'] == 'COMPLETED'
    assert second['audit']['version'] == 'v2'
    assert len(set(second['audit']['participant_models'].values())) == 7
    assert any('Displayed run' in c.value and 'Version 2' in c.value for c in app.caption)
    pack = load_asset_pack(Path.cwd())
    dossier = build_markdown_dossier(second, pack)
    for role, model in second['audit']['participant_models'].items():
        assert model in dossier and model in build_role_markdown_report(role, second, pack)
    for n in (2, 3, 1, 0):
        nav = next(r for r in app.radio if r.label == 'Navigation')
        assert list(nav.options) == ['The case', 'Arguments', 'Judgments', 'Evaluation and audit']
        nav.set_value(nav.options[n]).run()
        assert not app.exception
        if n == 2:
            assert sum('VERDICT:' in m.value for m in app.markdown) == 3


def test_hosted_sessions_do_not_discover_each_other_or_offer_paid_execution(tmp_path, monkeypatch):
    monkeypatch.setenv('RUNS_DIR', str(tmp_path))
    monkeypatch.setenv('TRIBUNAL_HOSTED', '1')
    monkeypatch.delenv('TRIBUNAL_ACCESS_CODE', raising=False)
    monkeypatch.delenv('TRIBUNAL_ALLOW_LIVE', raising=False)
    blocked = launch()
    assert blocked.error and not blocked.button
    monkeypatch.setenv('TRIBUNAL_ACCESS_CODE', 'test-only')
    folders = []
    with patch('ui.data_service.discover_run_files') as discover, \
            patch('ui.data_service.discover_run_audit_artifacts') as artifacts:
        for _ in range(2):
            app = launch()
            assert [b.label for b in app.button] == ['Enter Tribunal']
            app.text_input[0].set_value('test-only')
            app.button[0].click().run()
            assert not app.exception
            assert not any('OpenRouter' in option for s in app.selectbox for option in s.options)
            run = execute(app)
            assert run['execution_state'] == 'COMPLETED'
            folders.append(Path(run['audit']['run_directory']).parent)
            nav = next(r for r in app.radio if r.label == 'Navigation')
            nav.set_value('Evaluation and audit').run()
            assert not app.exception
        assert folders[0] != folders[1] and all(f.parent == tmp_path for f in folders)
        discover.assert_not_called()
        artifacts.assert_not_called()


def test_live_version_switch_requires_new_confirmation(tmp_path, monkeypatch):
    monkeypatch.setenv('RUNS_DIR', str(tmp_path))
    monkeypatch.setenv('PYTHON_DOTENV_DISABLED', '1')
    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    monkeypatch.setenv('OPENROUTER_MODEL', 'test/shared')
    monkeypatch.setenv('OPENROUTER_EVALUATOR_MODEL', 'test/evaluator')
    with patch('ui.data_service.try_run_backend_tribunal') as run:
        app = launch()
        mode = next(s for s in app.selectbox if s.label == 'How to run')
        mode.set_value('Live execution').run()
        app.checkbox(key='confirm_v1_True').check().run()
        app.selectbox(key='tribunal_version').set_value('v2').run()
        assert not app.checkbox(key='confirm_v2_True').value
        execute(app, 'Run Tribunal')
        run.assert_not_called()
        assert 'blocked' in app.session_state['run_notice']
