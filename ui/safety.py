"""Server policy, session-local downloads and untrusted file boundaries."""
import base64
from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
import hmac
import html
import json
import os
from pathlib import Path
import re
from threading import BoundedSemaphore
from time import monotonic

import streamlit as st
from src.config import Settings
from src.result_integrity import parse_json
from src.routing import DEFAULT_PANEL


_paid = BoundedSemaphore(1)
_offline = BoundedSemaphore(3)
_paid_available_at = 0
_hosted_start = ContextVar('hosted_paid_start', default=False)
DEPLOYMENT_SOURCE = 'Deployment snapshot'
REVIEWER = 'google/gemini-3.5-flash'


def hosted():
    return os.getenv('TRIBUNAL_HOSTED', '0') != '0'


def live_available():
    return live_unavailable_reason() is None


def live_unavailable_reason():
    """Explain hosted configuration using fixed messages, without a provider call."""
    if not hosted():
        return None
    if os.getenv('TRIBUNAL_ALLOW_LIVE') != '1':
        return 'Live execution is disabled. The administrator must set TRIBUNAL_ALLOW_LIVE=1 after authorizing spending.'
    if 'TRIBUNAL_INSTRUCTOR_CODE' in os.environ:
        try:
            hosted_live_settings('v1')
        except LiveConfigurationError as exc:
            return str(exc)
        return None
    permit = Path(os.getenv('TRIBUNAL_LIVE_PERMIT', ''))
    password = os.getenv('TRIBUNAL_LIVE_CODE', '')
    if permit.is_absolute() and permit.is_file() and len(password) >= 20 and password != os.getenv('TRIBUNAL_ACCESS_CODE'):
        return None
    if os.getenv('TRIBUNAL_LIVE_PERMIT') or password:
        return 'The supervised local execution permit is missing, invalid or already used. Render requires TRIBUNAL_INSTRUCTOR_CODE instead.'
    return 'TRIBUNAL_INSTRUCTOR_CODE is missing. Configure a separate instructor code on the server.'


class LiveConfigurationError(ValueError):
    """Hosted configuration error safe to display to a signed-in course user."""


def hosted_live_settings(version):
    instructor = os.getenv('TRIBUNAL_INSTRUCTOR_CODE', '')
    access = os.getenv('TRIBUNAL_ACCESS_CODE', '')
    if os.getenv('TRIBUNAL_ALLOW_LIVE') != '1':
        raise LiveConfigurationError('Live execution is disabled (TRIBUNAL_ALLOW_LIVE).')
    if 'TRIBUNAL_INSTRUCTOR_CODE' in os.environ and (
            len(instructor.strip()) < 32 or len(access.strip()) < 32 or instructor == access):
        raise LiveConfigurationError('Set distinct course and instructor codes of at least 32 characters.')
    missing = [name for name in ('OPENROUTER_API_KEY', 'OPENROUTER_MODEL', 'OPENROUTER_EVALUATOR_MODEL')
               if not os.getenv(name, '').strip()]
    if missing:
        raise LiveConfigurationError('Missing server configuration: ' + ', '.join(missing) + '.')
    try:
        live_cooldown()
        settings = Settings.from_env('live', True, version)
    except (ValueError, OSError):
        raise LiveConfigurationError('Invalid server configuration. Check the model settings, trusted endpoint, run limits and cooldown.') from None
    if (settings.max_cost_usd > .50 or settings.max_api_attempts > 50
            or settings.max_output_tokens > 4000 or settings.concurrency > 3 or settings.timeout > 90
            or settings.api_key in (instructor, access)
            or settings.model != DEFAULT_PANEL[0] or settings.panel != DEFAULT_PANEL
            or settings.evaluator_model != REVIEWER):
        raise LiveConfigurationError('Check the approved models, run limits and that the API key differs from both access codes.')
    return settings


def live_cooldown():
    seconds = int(os.getenv('TRIBUNAL_LIVE_COOLDOWN_SECONDS', '60'))
    if not 1 <= seconds <= 3600:
        raise ValueError('Invalid hosted live cooldown.')
    return seconds


def consume_hosted_start():
    """The UI can use the server-issued authorization once within the slot."""
    if not _hosted_start.get():
        raise PermissionError('Paid execution requires a fresh instructor authorization. Confirm a new start from The case.')
    _hosted_start.set(False)


@contextmanager
def execution_slot(live, code='', *, confirmed=False, course_access=False):
    global _paid_available_at
    lock = _paid if live else _offline
    if not lock.acquire(blocking=False):
        raise PermissionError('Another execution is in progress. Wait for it to finish.')
    try:
        cooldown = 60
        legacy = live and hosted() and 'TRIBUNAL_INSTRUCTOR_CODE' not in os.environ
        if live and hosted():
            reason = live_unavailable_reason()
            if reason:
                raise PermissionError(reason)
            secret = os.getenv('TRIBUNAL_LIVE_CODE' if legacy else 'TRIBUNAL_INSTRUCTOR_CODE', '')
            if not legacy and not course_access:
                raise PermissionError('Course access is not active. Sign in again before starting a run.')
            if not legacy and not confirmed:
                raise PermissionError('Confirm the paid request before starting a run.')
            if not hmac.compare_digest(code.encode(), secret.encode()):
                raise PermissionError('Paid execution requires a separate instructor authorization. The instructor code was not accepted.')
            if legacy:
                try:
                    Path(os.environ['TRIBUNAL_LIVE_PERMIT']).unlink()
                except OSError:
                    raise PermissionError('Live authorization unavailable. Ask the administrator to check receipts.') from None
            else:
                cooldown = live_cooldown()
        if live and not legacy and monotonic() < _paid_available_at:
            raise PermissionError('A paid run just ended. Check its receipts and wait for the live cooldown to finish.')
        token = _hosted_start.set(live and hosted())
        try:
            yield
        finally:
            _hosted_start.reset(token)
            if live:
                _paid_available_at = monotonic() + cooldown
    finally:
        lock.release()


def uploaded_json(upload, *, charge=False):
    raw = upload.getvalue()
    if not upload.name.lower().endswith('.json') or len(raw) > (65536 if charge else 2 * 1024**2):
        raise ValueError('File type or size')
    data = parse_json(raw.decode('utf-8-sig'))
    # Reject non-finite numbers and lone surrogates before display or export.
    json.dumps(data, ensure_ascii=False, allow_nan=False).encode()
    return data


def export_snapshot(data):
    """Keep the public contract, with a relative identity in place of a server path."""
    copy = deepcopy(data)
    audit = copy.get('audit') or {}
    if 'run_directory' in audit:
        audit['run_directory'] = copy['run_id']
    for key in list(audit):
        if key not in {'run_directory', 'prompt_hashes', 'participant_models', 'model', 'version',
                       'evaluator_model', 'usage', 'started_at', 'elapsed_seconds', 'evidence_hash',
                       'judge_input_hash', 'attempt_history', 'inspection_provenance'}:
            del audit[key]
    return copy


def ensure_safe(data):
    # Refuse suspicious imported text rather than altering signed-off fields
    # or producing clickable external content in an exported Markdown report.
    text = json.dumps(data, ensure_ascii=False)
    if re.search(r'(?i)sk-(?:or-|proj-)|bearer\s+\S+|https?://|<[a-z!/]|!\[|javascript:|[a-z]:\\\\|/(?:home|users|tmp|var)/', text):
        raise ValueError('Unsafe text in file')
    if hosted():
        for key in ('OPENROUTER_API_KEY', 'TRIBUNAL_ACCESS_CODE', 'TRIBUNAL_LIVE_CODE', 'TRIBUNAL_INSTRUCTOR_CODE'):
            value = os.getenv(key)
            if value and value in text:
                raise ValueError('Private value in file')
    meta = data['audit']
    for name in ('model', 'evaluator_model', 'started_at', 'elapsed_seconds'):
        if isinstance(meta.get(name), (dict, list)):
            raise ValueError('Invalid run metadata')
    usage = meta.get('usage')
    if usage is not None:
        if not isinstance(usage, dict) or not isinstance(usage.get('calls', []), list):
            raise ValueError('Invalid usage')
        if any(not isinstance(call, dict) or any(isinstance(v, (list, dict)) for v in call.values())
               for call in usage.get('calls', [])):
            raise ValueError('Invalid receipt')
    history = meta.get('attempt_history', {})
    if not isinstance(history, dict):
        raise ValueError('Invalid history')
    for events in history.values():
        if not isinstance(events, list) or any(
            not isinstance(event, dict) or not isinstance(event.get('attempt'), int)
            or not isinstance(event.get('review'), str) or not isinstance(event.get('issues'), list)
            or not all(isinstance(code, str) for code in event['issues']) for event in events
        ):
            raise ValueError('Invalid attempts')


def download(*, label, data, file_name, mime, **kwargs):
    if not hosted():
        return st.download_button(label=label, data=data, file_name=file_name, mime=mime, on_click='ignore', **kwargs)
    # Streamlit's shared media URL can be copied between sessions. Send an
    # inline attachment only over the authenticated session's own connection.
    import streamlit.components.v1 as components
    encoded = base64.b64encode(data.encode()).decode('ascii')
    link = (f'<a download="{html.escape(file_name)}" href="data:{mime};base64,{encoded}" '
            'style="display:block;text-align:center;padding:9px;border:1px solid #b8b09d;'
            'border-radius:6px;color:#18365c;background:white;font:16px sans-serif">'
            f'{html.escape(label)}</a>')
    components.html(link, height=54)
