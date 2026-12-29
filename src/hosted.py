"""Prepare the private Streamlit application on an ephemeral host."""
import base64
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

from . import evidence


NAMES = ('original_asset_pack.md', 'charge_sheet.md', 'agreed_facts.json',
         *(f'advocates/{role}.md' for role in evidence.ADVOCATES),
         *(f'judges/{role}.md' for role in evidence.JUDGES))
SECRET = 'tribunal-assets.json'


def check_case():
    evidence.accept_charge_sheet()
    for role in evidence.ROLES:
        evidence.profile(role)


def encode(directory):
    files = {name: base64.b64encode((directory / name).read_bytes()).decode('ascii')
             for name in NAMES}
    return json.dumps(files, separators=(',', ':')).encode('ascii')


def pack():
    check_case()
    payload = encode(evidence.ROOT / 'assets')
    if len(payload) > 1_000_000:
        raise ValueError
    target = evidence.ROOT / 'runs' / SECRET
    target.parent.mkdir(mode=0o700, exist_ok=True)
    with target.open('xb') as file:
        file.write(payload)
    print(f'Private runs/{SECRET}: {len(payload)} bytes. SHA-256: {hashlib.sha256(payload).hexdigest()}')


def provision(source, expected, root):
    with source.open('rb') as file:
        payload = file.read(1_000_001).strip()
    if len(payload) > 1_000_000 or hashlib.sha256(payload).hexdigest() != expected:
        raise ValueError
    files = json.loads(payload)
    if not isinstance(files, dict) or set(files) != set(NAMES):
        raise ValueError
    # Write only the fixed local inventory. Never replace an existing pack.
    target = root / 'assets'
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=root) as staging:
            folder = Path(staging) / 'assets'
            for name in NAMES:
                path = folder / name
                path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
                path.write_bytes(base64.b64decode(files[name], validate=True))
            folder.rename(target)
    if encode(target) != payload:
        raise ValueError


def configure():
    env = os.environ
    port = int(env.get('PORT', '10000'))
    code = env.get('TRIBUNAL_ACCESS_CODE', '')
    allow_live = env.get('TRIBUNAL_ALLOW_LIVE', '0')
    if (not 1 <= port <= 65535 or len(code.strip()) < 32
            or env.get('TRIBUNAL_HOSTED', '1') != '1'
            or allow_live not in ('0', '1')
            or any(env.get(key) for key in ('OPENAI_API_KEY', 'TRIBUNAL_LIVE_PERMIT', 'TRIBUNAL_LIVE_CODE'))):
        raise ValueError
    if allow_live == '0':
        env.pop('OPENROUTER_API_KEY', None)
    env.setdefault('MAX_CONCURRENCY', '3')
    env.update(TRIBUNAL_HOSTED='1', TRIBUNAL_ALLOW_LIVE=allow_live, PYTHON_DOTENV_DISABLED='1',
               RUNS_DIR=tempfile.mkdtemp(prefix='tribunal-'))
    return [sys.executable, '-m', 'streamlit', 'run', 'app.py', '--server.address=0.0.0.0',
            f'--server.port={port}', '--server.headless=true', '--server.fileWatcherType=none',
            '--server.enableStaticServing=false', '--server.enableCORS=true',
            '--server.enableXsrfProtection=true', '--client.showErrorDetails=none']


def main():
    failure = 'Run from the repository root: python -m src.hosted [pack]'
    try:
        if Path.cwd() != evidence.ROOT:
            raise ValueError
        if os.name == 'posix':
            os.umask(0o077)
        if sys.argv[1:] == ['pack']:
            failure = 'Verify the ten authorized files and ensure the private output in runs/ does not already exist.'
            return pack()
        if sys.argv[1:]:
            raise ValueError
        failure = ('Check PORT, temporary storage and a random TRIBUNAL_ACCESS_CODE (32+ characters). '
                   'Use TRIBUNAL_ALLOW_LIVE=0 or 1. Remove the legacy permit settings and OPENAI_API_KEY.')
        command = configure()
        failure = 'Check the private tribunal-assets.json secret file, TRIBUNAL_ASSET_SHA256 and clean checkout.'
        directory = Path(os.getenv('TRIBUNAL_SECRET_DIR', '/etc/secrets'))
        if not directory.is_absolute():
            raise ValueError
        provision(directory / SECRET, os.environ['TRIBUNAL_ASSET_SHA256'], evidence.ROOT)
        failure = 'Verify the authorized case, registry and seven profiles. Install requirements-render.txt.'
        check_case()
        from ui.asset_loader import load_asset_pack
        load_asset_pack()
        failure = 'Streamlit startup failed. Check the Python runtime and requirements-render.txt.'
        os.execv(command[0], command)
    except Exception:
        raise SystemExit('Tribunal startup: ' + failure) from None


if __name__ == '__main__':
    main()
