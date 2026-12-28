"""Assignment is the only difference between the two participant panels."""
import re

from .evidence import ROLES


# Configurable candidates, in ROLES order. Verify availability before a live run.
DEFAULT_PANEL = (
    'google/gemini-3.1-flash-lite',
    'openai/gpt-4.1-mini',
    'google/gemini-2.5-flash-lite',
    'openai/gpt-6-luna',
    'openai/gpt-4o-mini',
    'openai/gpt-5-mini',
    'openai/gpt-6-luna-pro',
)


def model_identity(model):
    if (not isinstance(model, str) or not re.fullmatch(r'[\w.-]+/[\w.-]+', model, re.ASCII)
            or model.casefold().startswith('openrouter/')):
        raise ValueError('Use a specific provider/model ID without routing suffixes.')
    # OpenRouter may report a dated release for an undated alias.
    return re.sub(r'-\d{4}-\d{2}-\d{2}$', '', model.casefold())


def validate_panel(version, models):
    if version not in ('v1', 'v2') or not isinstance(models, dict) or set(models) != set(ROLES):
        raise ValueError('Select v1 or v2 and assign all seven participants.')
    identities = {model_identity(value) for value in models.values()}
    if len(identities) != (1 if version == 'v1' else 7):
        raise ValueError('Version 1 needs one shared model; version 2 needs seven distinct models.')


def assign_models(version, mode, shared, panel):
    if mode == 'mock':
        shared = 'fixture/shared'
        panel = tuple('fixture/' + role for role in ROLES)
    if version == 'v1':
        panel = (shared,) * len(ROLES)
    if len(panel) != len(ROLES):
        raise ValueError('OPENROUTER_V2_MODELS needs seven comma-separated model IDs.')
    models = dict(zip(ROLES, panel))
    validate_panel(version, models)
    return models
