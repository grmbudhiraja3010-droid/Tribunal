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


class _AccountCreditsNotVisible(PermissionError):
    """The inference key cannot inspect the account balance."""


_CREDIT_VISIBILITY_MESSAGES = (
    'Only management keys can fetch credits for an account',
    'Only management keys can perform this operation',
)


def _is_credit_visibility_denial(response):
    # Match the documented /credits permission error, not every 403:
    # a provider budget hold can also return 403 with spending metadata.
    try:
        body = parse_json(response.text)
        error = body['error']
        return ('data' not in body
                and type(error['code']) is int and error['code'] == 403
                and error['message'] in _CREDIT_VISIBILITY_MESSAGES
                and error.get('metadata') in (None, {})
                and body.get('openrouter_metadata') in (None, {})
                and 'Retry-After' not in response.headers)
    except (KeyError, TypeError, ValueError, RecursionError):
        return False


def _read(client, endpoint):
    try:
        response = client.get(endpoint)
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status == 401:
            message = f'OpenRouter rejected the API key (401 /{endpoint}). Ask the administrator to check OPENROUTER_API_KEY.'
        elif status == 402:
            message = f'Insufficient OpenRouter allowance (402 /{endpoint}). Ask the administrator to check the key limit and account credits.'
        elif status == 403 and endpoint == 'credits':
            if _is_credit_visibility_denial(response):
                raise _AccountCreditsNotVisible from None
            message = 'OpenRouter returned an unrecognized account-credit denial or spending restriction (403 /credits). No model requests were started.'
        elif status == 403:
            message = 'OpenRouter denied key-information access (403 /key). Ask the administrator to check key permissions and restrictions.'
        else:
            message = f'OpenRouter spending protection could not be verified (/{endpoint}, HTTP {status}).'
        raise PermissionError(message) from None
    except httpx.RequestError:
        raise PermissionError(f'OpenRouter /{endpoint} could not be reached. No model requests were started.') from None
    body = parse_json(response.text)
    if response.status_code != 200 or not isinstance(body, dict) or 'error' in body:
        raise ValueError
    return body['data']


def require_credits(settings, *, transport=None):
    """Verify the key and its budgets; also check account credits when visible."""
    needed = Decimal(str(settings.max_cost_usd))
    with httpx.Client(timeout=8, trust_env=False, follow_redirects=False, transport=transport,
                      base_url='https://openrouter.ai/api/v1/',
                      headers={'Authorization': 'Bearer ' + settings.api_key}) as client:
        try:
            key = _read(client, 'key')
            limit = _amount(key['limit'])
            remaining = _amount(key['limit_remaining'])
            if (not 0 < limit <= 5 or remaining > limit or key['limit_reset'] is not None
                    or key.get('is_management_key', False) is not False):
                raise ValueError
            budgets = key.get('budgets', [])
            if not isinstance(budgets, list):
                raise ValueError
            effective = key.get('effective_budget')
            if effective is not None:
                budgets = [*budgets, effective]
            for budget in budgets:
                remaining = min(remaining, _amount(budget['remaining_usd']))
        except (KeyError, TypeError, ValueError, RecursionError):
            raise PermissionError('OpenRouter spending protection could not be verified (/key). A limited inference key with a non-resetting limit of USD 5 or less is required.') from None
        if remaining < needed:
            raise PermissionError('Insufficient OpenRouter key or applied-budget allowance for this run.')
        try:
            account = _read(client, 'credits')
            credits, used = _amount(account['total_credits']), _amount(account['total_usage'])
            if credits < 0 or used < 0:
                raise ValueError
        except _AccountCreditsNotVisible:
            # The entire key/budget reservation was checked above. OpenRouter
            # still enforces account funding when each model request arrives.
            return
        except (KeyError, TypeError, ValueError, RecursionError):
            raise PermissionError('OpenRouter account credits could not be verified (/credits). No model requests were started.') from None
        # Restricted or expiring grants are not guaranteed to cover this panel.
        if credits - used < needed:
            raise PermissionError('Insufficient OpenRouter account credits for this run.')
