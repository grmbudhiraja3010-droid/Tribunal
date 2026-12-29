"""Read-only, owner-provisioned deployment snapshots."""
from datetime import datetime
import hashlib
import os
from pathlib import Path
import re

from src.evidence import ROOT
from src.result_integrity import ROLES, parse_json
from src.routing import DEFAULT_PANEL, assign_models
from ui.data_service import validate_result_input
from ui.safety import REVIEWER, ensure_safe, export_snapshot, hosted


def load_deployment_snapshot(version):
    """Return an approved complete live-format panel or a generic unavailable error."""
    try:
        if version not in ('v1', 'v2'):
            raise ValueError
        expected = os.getenv(f'TRIBUNAL_{version.upper()}_SHA256', '').lower()
        if not re.fullmatch(r'[0-9a-f]{64}', expected):
            raise ValueError
        if hosted():
            directory = Path(os.getenv('TRIBUNAL_SECRET_DIR', '/etc/secrets'))
        else:
            directory = Path(os.getenv('TRIBUNAL_SNAPSHOT_DIR', str(ROOT / 'runs' / 'deployment')))
        if not directory.is_absolute():
            raise ValueError
        with (directory / f'{version}-snapshot.json').open('rb') as file:
            payload = file.read(1_000_001)
        if len(payload) > 1_000_000 or hashlib.sha256(payload).hexdigest() != expected:
            raise ValueError
        data = parse_json(payload.decode('utf-8'))
        if not validate_result_input(data)[0]:
            raise ValueError
        audit = data['audit']
        if (data['mode'] != 'live' or data['execution_state'] != 'COMPLETED'
                or audit['version'] != version or audit['run_directory'] != data['run_id']
                or audit['participant_models'] != assign_models(version, 'live', DEFAULT_PANEL[0], DEFAULT_PANEL)
                or audit['evaluator_model'] != REVIEWER
                or datetime.fromisoformat(audit['started_at']).utcoffset() is None
                or any(data['validations'][role]['semantic_status'] != 'passed' for role in ROLES)
                or data != export_snapshot(data)):
            raise ValueError
        ensure_safe(data)
        return data
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        raise ValueError('This previous AI result is unavailable. Ask the administrator to check the approved snapshot and checksum.') from None
