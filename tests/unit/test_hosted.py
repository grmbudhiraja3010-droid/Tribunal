import hashlib
import os
from pathlib import Path
import sys

import pytest

from src import evidence, hosted
from src.config import Settings
from ui.safety import execution_slot, live_available


@pytest.fixture
def service(tmp_path, monkeypatch):
    monkeypatch.setattr(os, 'environ', os.environ.copy())
    for key in ('OPENAI_API_KEY', 'OPENROUTER_API_KEY', 'TRIBUNAL_LIVE_CODE',
                'TRIBUNAL_LIVE_PERMIT', 'TRIBUNAL_HOSTED', 'TRIBUNAL_ALLOW_LIVE',
                'RUNS_DIR', 'PYTHON_DOTENV_DISABLED'):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv('TRIBUNAL_ACCESS_CODE', 'x' * 40)
    monkeypatch.setenv('PORT', '17219')
    monkeypatch.setenv('TRIBUNAL_SECRET_DIR', str(tmp_path))
    monkeypatch.setattr(sys, 'argv', ['hosted'])
    monkeypatch.setattr(hosted.tempfile, 'mkdtemp', lambda **kw: str(tmp_path / 'private'))
    monkeypatch.setattr(os, 'umask', lambda _: None, raising=False)
    monkeypatch.setattr(os, 'execv', lambda *_: pytest.fail('Unexpected launch'))
    return tmp_path / hosted.SECRET


@pytest.mark.parametrize('key,value', [
    ('PORT', '65536'), ('PORT', 'invalid'), ('TRIBUNAL_ACCESS_CODE', 'weak'),
    ('TRIBUNAL_HOSTED', '0'), ('TRIBUNAL_ALLOW_LIVE', '2'),
    ('OPENAI_API_KEY', 'synthetic'), ('TRIBUNAL_LIVE_PERMIT', '/tmp/permit'),
])
def test_invalid_host_settings(service, monkeypatch, key, value):
    monkeypatch.setenv(key, value)
    with pytest.raises(SystemExit, match='Check PORT') as error:
        hosted.main()
    assert 'synthetic' not in str(error.value)


def test_private_mount_and_unchanged_inputs(tmp_path, monkeypatch):
    payload = hosted.encode(evidence.ROOT / 'assets')
    source = tmp_path / hosted.SECRET
    source.write_bytes(payload + b'\r\n')
    checksum = hashlib.sha256(payload).hexdigest()
    hosted.provision(source, checksum, tmp_path)
    assert len(hosted.NAMES) == 10 and len(payload) < 1_000_000
    assert hosted.encode(tmp_path / 'assets') == payload
    monkeypatch.setattr(evidence, 'ROOT', tmp_path)
    hosted.check_case()
    from ui.asset_loader import load_asset_pack
    assert load_asset_pack(tmp_path)
    path = tmp_path / 'assets/judges/kant.md'
    path.write_bytes(b'changed')
    with pytest.raises(ValueError):
        hosted.provision(source, checksum, tmp_path)
    assert path.read_bytes() == b'changed'


def test_missing_or_invalid_secret(service, monkeypatch):
    monkeypatch.setenv('TRIBUNAL_ASSET_SHA256', '0' * 64)
    for data in (None, b'private malformed content', b'{"../escape":"X"}'):
        if data:
            service.write_bytes(data)
        if data and data.startswith(b'{'):
            monkeypatch.setenv('TRIBUNAL_ASSET_SHA256', hashlib.sha256(data).hexdigest())
        with pytest.raises(SystemExit, match='secret file') as error:
            hosted.main()
        assert str(service.parent) not in str(error.value)
        assert 'malformed content' not in str(error.value)


def test_host_command_is_offline(service, monkeypatch):
    monkeypatch.setenv('OPENROUTER_API_KEY', 'unused-offline')
    service.write_bytes(hosted.encode(evidence.ROOT / 'assets'))
    monkeypatch.setenv('TRIBUNAL_ASSET_SHA256', hashlib.sha256(service.read_bytes()).hexdigest())
    launched = []
    monkeypatch.setattr(os, 'execv', lambda exe, args: launched.append(args))
    hosted.main()
    command, = launched
    assert command[:5] == [sys.executable, '-m', 'streamlit', 'run', 'app.py']
    assert {'--server.address=0.0.0.0', '--server.port=17219',
            '--server.enableStaticServing=false'} <= set(command)
    assert os.environ['TRIBUNAL_HOSTED'] == os.environ['PYTHON_DOTENV_DISABLED'] == '1'
    assert Path(os.environ['RUNS_DIR']).is_absolute()
    assert not live_available()
    assert 'OPENROUTER_API_KEY' not in os.environ
    with pytest.raises(PermissionError), execution_slot(True, 'invalid'):
        pytest.fail('Unauthorized paid execution')
    with pytest.raises(ValueError, match='OPENROUTER_API_KEY'):
        Settings.from_env('live', True, 'v2')
    assert (evidence.ROOT / 'requirements-render.txt').read_text().splitlines()[:2] == [
        '-r requirements.txt', '-r requirements-ui.txt']


def test_host_command_preserves_optional_live_settings(service, monkeypatch):
    monkeypatch.setenv('TRIBUNAL_ALLOW_LIVE', '1')
    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    monkeypatch.setenv('TRIBUNAL_INSTRUCTOR_CODE', 'i' * 40)
    command = hosted.configure()
    assert '--server.port=17219' in command
    assert os.environ['TRIBUNAL_ALLOW_LIVE'] == '1'
    assert os.environ['OPENROUTER_API_KEY'] == 'synthetic'
    assert 'synthetic' not in ' '.join(command)
