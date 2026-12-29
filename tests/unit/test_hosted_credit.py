import asyncio
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from src.config import Settings
from src.errors import RequestBudgetExceeded
from src.hosted_credit import require_credits
from src.llm_client import OpenRouterProvider


@pytest.mark.parametrize('key,account,status,error', [
    ({}, {}, 200, None),
    ({'limit_remaining': .49}, {}, 200, 'Insufficient'),
    ({}, {'total_usage': 4.51, 'grant_credits': 3}, 200, 'Insufficient'),
    ({'effective_budget': {'remaining_usd': .49}}, {}, 200, 'Insufficient'),
    ({'limit_remaining': None}, {}, 200, 'could not be verified'),
    ({'limit': None}, {}, 200, 'could not be verified'),
    ({'limit_reset': 'monthly'}, {}, 200, 'could not be verified'),
    ({'limit': 10}, {}, 200, 'could not be verified'),
    ({}, {'total_credits': None}, 200, 'could not be verified'),
    ({}, {}, 401, 'rejected the API key'),
    ({}, {}, 402, 'Insufficient'),
    ({}, {}, 403, 'denied account-credit access'),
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
        return httpx.Response(status, headers={'location': 'https://example.invalid/'},
                              json={'data': {'total_credits': 5, 'total_usage': 4, **account},
                                    'error': {'message': 'private-response-marker'}})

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
