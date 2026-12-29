"""Read-only OpenRouter spending checks for the shared hosted key."""
from decimal import Decimal

import httpx

from .result_integrity import parse_json


def _amount(value):
    if type(value) not in (int, float):
        raise ValueError
    amount = Decimal(str(value))
    if not amount.is_finite():
        raise ValueError
    return amount


def require_credits(settings, *, transport=None):
    """Require a real non-resetting key ceiling and funded account headroom."""
    try:
        with httpx.Client(timeout=8, trust_env=False, follow_redirects=False, transport=transport,
                          base_url='https://openrouter.ai/api/v1/',
                          headers={'Authorization': 'Bearer ' + settings.api_key}) as client:
            def read(endpoint):
                response = client.get(endpoint)
                response.raise_for_status()
                return parse_json(response.text)['data']

            key = read('key')
            limit = _amount(key['limit'])
            remaining = _amount(key['limit_remaining'])
            if (not 0 < limit <= 5 or remaining > limit or key['limit_reset'] is not None
                    or key.get('is_management_key', False) is not False):
                raise ValueError
            effective = key.get('effective_budget')
            if effective is not None:
                remaining = min(remaining, _amount(effective['remaining_usd']))
            account = read('credits')
            credits, used = _amount(account['total_credits']), _amount(account['total_usage'])
            if credits < 0 or used < 0:
                raise ValueError
    except (httpx.HTTPError, KeyError, TypeError, ValueError, RecursionError):
        raise PermissionError('OpenRouter spending protection could not be verified. Ask the administrator to check the key limit and account credits.') from None
    # Do not treat restricted or expiring grants as available to this panel.
    if min(remaining, credits - used) < Decimal(str(settings.max_cost_usd)):
        raise PermissionError('Insufficient OpenRouter allowance for this run. Ask the administrator to check the key limit and account credits.')
