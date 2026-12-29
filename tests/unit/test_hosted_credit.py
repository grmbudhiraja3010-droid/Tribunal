import asyncio
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
from openai import APIStatusError
import pytest

from src.config import Settings
from src.errors import RequestBudgetExceeded
from src.hosted_credit import require_credits
from src.llm_client import OpenRouterProvider


CREDITS_HIDDEN = {'code': 403, 'message': 'Only management keys can fetch credits for an account'}
CREDITS_HIDDEN_ALT = {'code': 403, 'message': 'Only management keys can perform this operation'}


@pytest.mark.parametrize('key,account,status,error', [
    ({}, {}, 200, None),
    ({'limit_remaining': .49}, {}, 200, 'Insufficient'),
    ({}, {'total_usage': 4.51, 'grant_credits': 3}, 200, 'Insufficient'),
    ({'effective_budget': {'remaining_usd': .49}}, {}, 200, 'Insufficient'),
    ({'budgets': [{'remaining_usd': .49}], 'effective_budget': {'remaining_usd': 1}}, {}, 200, 'Insufficient'),
    ({'budgets': None}, {}, 200, 'could not be verified'),
    ({'budgets': [{}]}, {}, 200, 'could not be verified'),
    ({'limit_remaining': None}, {}, 200, 'could not be verified'),
    ({'limit': None}, {}, 200, 'could not be verified'),
    ({'limit_reset': 'monthly'}, {}, 200, 'could not be verified'),
    ({'limit': 10}, {}, 200, 'could not be verified'),
    ({}, {'total_credits': None}, 200, 'could not be verified'),
    ({}, {}, 401, 'rejected the API key'),
    ({}, {}, 402, 'Insufficient'),
    ({}, {}, 403, 'unrecognized account-credit denial'),
    ({}, {}, 429, 'could not be verified'),
    ({}, {}, 503, 'could not be verified'),
    ({}, {}, 302, 'could not be verified'),
])
def test_shared_credit_checks(key, account, status, error):
    settings = Settings(mode='live', api_key='credit-test-key', model='test/shared')
    seen = []

    def respond(request):
        assert request.url.host == 'openrouter.ai' and request.url.scheme == 'https'
        assert request.method == 'GET' and request.headers['Authorization'] == 'Bearer credit-test-key'
        seen.append(request.url.path)
        if request.url.path == '/api/v1/key':
            return httpx.Response(200, json={'data': {'limit': 5, 'limit_remaining': 1, 'limit_reset': None, **key}})
        assert request.url.path == '/api/v1/credits'
        body = ({'data': {'total_credits': 5, 'total_usage': 4, **account}} if status == 200
                else {'error': {'message': 'private-response-marker'}})
        return httpx.Response(status, headers={'location': 'https://example.invalid/'}, json=body)

    transport = httpx.MockTransport(respond)
    if error:
        with pytest.raises(PermissionError, match=error) as caught:
            require_credits(settings, transport=transport)
        assert settings.api_key not in str(caught.value)
        assert 'private-response-marker' not in str(caught.value)
    else:
        require_credits(settings, transport=transport)
        assert seen == ['/api/v1/key', '/api/v1/credits']
    assert len(seen) <= 2


@pytest.mark.parametrize('hidden_error', [CREDITS_HIDDEN, CREDITS_HIDDEN_ALT])
@pytest.mark.parametrize('changes,allowed', [
    ({}, True),
    ({'limit_remaining': .499}, False),
    ({'limit_remaining': .50, 'budgets': [{'remaining_usd': .50}]}, True),
    ({'limit': None}, False),
    ({'limit_reset': 'monthly'}, False),
    ({'is_management_key': True}, False),
    ({'budgets': [{'remaining_usd': .49}]}, False),
    ({'effective_budget': {'remaining_usd': 0}}, False),
])
def test_restricted_inference_key_requires_full_verified_reservation(changes, allowed, hidden_error):
    settings = Settings(mode='live', api_key='student-test-key', model='test/shared')
    seen = []

    def respond(request):
        seen.append(request.url.path)
        if request.url.path == '/api/v1/key':
            return httpx.Response(200, json={'data': {'limit': 5, 'limit_remaining': 1.841139585,
                                                      'limit_reset': None, **changes}})
        return httpx.Response(403, json={'error': hidden_error})

    transport = httpx.MockTransport(respond)
    if allowed:
        require_credits(settings, transport=transport)
        assert seen == ['/api/v1/key', '/api/v1/credits']
    else:
        with pytest.raises(PermissionError):
            require_credits(settings, transport=transport)
        assert seen == ['/api/v1/key']


@pytest.mark.parametrize('status,body,headers', [
    (403, b'not a JSON response', {}),
    (403, b'{"error":{"message":"Only management keys can fetch credits for an account"}}', {}),
    (403, b'{"error":{"code":403,"message":"Only management keys can fetch credits for an account",'
          b'"metadata":{"limit_source":"openrouter_guardrail_budget"}}}', {}),
    (403, b'{"error":{"code":403,"message":"Only management keys can fetch credits for an account"}}',
     {'Retry-After': '2'}),
    (402, b'{"error":{"code":403,"message":"Only management keys can fetch credits for an account"}}', {}),
    (403, b'{"error":{"code":403,"message":"Only management keys can perform this operation",'
          b'"metadata":{"limit_source":"openrouter_guardrail_budget"}}}', {}),
    (200, b'{"data":null}', {}),
    (200, b'{"data":{"total_credits":5,"total_usage":3},"error":{"code":402}}', {}),
])
def test_account_check_fails_closed_for_hold_or_invalid_response(status, body, headers):
    settings = Settings(mode='live', api_key='student-test-key', model='test/shared')

    def respond(request):
        if request.url.path == '/api/v1/key':
            return httpx.Response(200, json={'data': {'limit': 5, 'limit_remaining': 1, 'limit_reset': None}})
        return httpx.Response(status, content=body, headers=headers)

    with pytest.raises(PermissionError):
        require_credits(settings, transport=httpx.MockTransport(respond))


@pytest.mark.parametrize('status,diagnostic', [(401, 'rejected the API key'), (402, 'Insufficient'),
                                               (403, 'denied key-information access'), (503, 'could not be verified')])
def test_key_endpoint_failures_never_continue_to_account(status, diagnostic):
    settings = Settings(mode='live', api_key='credit-test-key', model='test/shared')

    def respond(request):
        assert request.url.path == '/api/v1/key'
        return httpx.Response(status, json={'error': {'message': 'private-response-marker'}})

    with pytest.raises(PermissionError, match=diagnostic) as caught:
        require_credits(settings, transport=httpx.MockTransport(respond))
    assert 'private-response-marker' not in str(caught.value)


def test_queued_generation_sees_billing_hold_before_dispatch():
    async def run():
        settings = Settings(mode='live', api_key='synthetic', model='test/shared', concurrency=1)
        reply = SimpleNamespace(model=settings.model,
                                choices=[SimpleNamespace(message=SimpleNamespace(content='{}'))])
        with patch('src.llm_client.AsyncOpenAI') as sdk:
            create = sdk.return_value.chat.completions.create = AsyncMock(return_value=reply)
            provider = OpenRouterProvider(settings)
            results = await asyncio.gather(*(provider.generate('jon_snow', [], {'type': 'object'})
                                             for _ in range(3)), return_exceptions=True)
            assert all(isinstance(item, RequestBudgetExceeded) for item in results)
            assert create.await_count == provider.requests == 1
            assert provider.in_flight == 0 and provider.billing_blocked

            tiny = OpenRouterProvider(replace(settings, max_cost_usd=.001))
            with pytest.raises(RequestBudgetExceeded):
                await tiny.generate('jon_snow', [], {'type': 'object'})
            assert tiny.requests == 0 and create.await_count == 1
    asyncio.run(run())


def test_model_payment_required_stops_queued_dispatch_and_retains_reservation():
    async def run():
        settings = Settings(mode='live', api_key='synthetic', model='test/shared', concurrency=1)
        request = httpx.Request('POST', 'https://openrouter.ai/api/v1/chat/completions')
        rejected = APIStatusError('Insufficient account credits',
                                  response=httpx.Response(402, request=request), body=None)
        with patch('src.llm_client.AsyncOpenAI') as sdk:
            create = sdk.return_value.chat.completions.create = AsyncMock(side_effect=rejected)
            provider = OpenRouterProvider(settings)
            results = await asyncio.gather(*(provider.generate('jon_snow', [], {'type': 'object'})
                                             for _ in range(3)), return_exceptions=True)
            assert results[0] is rejected
            assert all(isinstance(error, RequestBudgetExceeded) for error in results[1:])
            assert create.await_count == provider.requests == 1
            usage = provider.usage_summary()
            assert usage['cost_usd'] is None
            assert usage['reported_plus_reserved_usd'] > 0
    asyncio.run(run())
