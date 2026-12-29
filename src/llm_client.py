import asyncio
import json
import math
import random
import time
import httpx
from jsonschema import Draft202012Validator
from openai import AsyncOpenAI, APIConnectionError, APITimeoutError, RateLimitError, InternalServerError, AuthenticationError, PermissionDeniedError
from .errors import ModelOutputError, RequestBudgetExceeded
from .routing import model_identity
from .result_integrity import parse_json


def output_limit(model, limit):
    """The listed Azure-only routes advertise the completion-token spelling."""
    if model_identity(model) in ('openai/gpt-4.1-nano', 'openai/gpt-5-mini', 'openai/gpt-5-nano'):
        return {'max_completion_tokens': limit}
    return {'max_tokens': limit}


class OpenRouterProvider:
    supports_field_repairs = True

    def __init__(self, settings):
        self.settings = settings
        self.client = AsyncOpenAI(api_key=settings.api_key, base_url=settings.base_url, max_retries=0,
                                  timeout=settings.timeout, http_client=httpx.AsyncClient(
                                      follow_redirects=False, trust_env=False, timeout=settings.timeout))
        self.lock = asyncio.Condition()
        self.in_flight = 0
        self.semaphore = asyncio.Semaphore(settings.concurrency)
        self.requests = 0
        self.calls = []
        self.committed_usd = 0.0
        self.billing_blocked = False

    def usage_summary(self):
        def total(field):
            if not self.calls or any(call.get(field) is None for call in self.calls):
                return None
            return round(sum(call[field] for call in self.calls), 10)

        return {'requests': self.requests, 'cost_usd': total('cost_usd'),
                'input_tokens': total('input_tokens'), 'output_tokens': total('output_tokens'),
                'reasoning_tokens': total('reasoning_tokens'),
                'max_cost_usd': self.settings.max_cost_usd,
                'reported_plus_reserved_usd': round(self.committed_usd, 10), 'calls': list(self.calls)}

    async def generate(self, role, messages, schema, evaluator=False):
        # Wait for a dispatch slot before reserving. A queued request must see
        # any billing hold raised by the previously finished request.
        async with self.semaphore:
            return await self._generate(role, messages, schema, evaluator)

    async def _generate(self, role, messages, schema, evaluator):
        model = self.settings.evaluator_model if evaluator else self.settings.participant_models[role]
        # USD per million tokens. Use bytes plus overhead for a conservative local
        # estimate. An unknown charge keeps its reservation, even after timeout.
        rates = {'prompt': 1.5, 'completion': 9} if evaluator else {'prompt': 0.4, 'completion': 2}
        size = len(json.dumps([messages, schema], ensure_ascii=False).encode('utf-8')) + 1024
        estimate = (size * rates['prompt'] + self.settings.max_output_tokens * rates['completion']) / 1_000_000
        options = {'provider': {'allow_fallbacks': False, 'require_parameters': True, 'max_price': rates}}
        if ((evaluator and model_identity(model) == 'google/gemini-3.5-flash') or
                model_identity(model) in ('openai/gpt-5-mini', 'openai/gpt-5-nano',
                                          'anthropic/claude-haiku-5.5', 'openai/gpt-6-luna-pro')):
            # These routes count substantial internal reasoning against the same
            # completion limit. Leave room for the complete schema on both panels.
            options['reasoning'] = {'effort': 'low'}
        for attempt in range(3):
            async with self.lock:
                # A conservative reservation for a pending review may be released
                # when its receipt arrives. Never spend it while waiting.
                while (self.in_flight and self.requests < self.settings.max_api_attempts and
                       self.committed_usd + estimate > self.settings.max_cost_usd):
                    await self.lock.wait()
                if (self.billing_blocked or self.requests >= self.settings.max_api_attempts or
                        self.committed_usd + estimate > self.settings.max_cost_usd):
                    raise RequestBudgetExceeded('Global API request budget exhausted')
                self.requests += 1
                self.in_flight += 1
                self.committed_usd += estimate
                call = {'role': role, 'evaluator': evaluator, 'requested': model,
                        'reserved_usd': estimate, 'returned': None, 'cost_usd': None,
                        'transport_attempt': attempt + 1}
                self.calls.append(call)
            try:
                started = time.monotonic()
                response = await self.client.chat.completions.create(
                    model=model,
                    messages=messages, response_format={'type': 'json_schema', 'json_schema': {'name': 'tribunal_output', 'strict': True, 'schema': schema}},
                    extra_body=options,
                    **output_limit(model, self.settings.max_output_tokens))
                call['elapsed_seconds'] = round(time.monotonic() - started, 3)
                usage = getattr(response, 'usage', None)
                reasoning = getattr(getattr(usage, 'completion_tokens_details', None), 'reasoning_tokens', None)
                if type(reasoning) is int and reasoning >= 0:
                    call['reasoning_tokens'] = reasoning
                cost = getattr(usage, 'cost', None)
                if type(cost) in (int, float) and math.isfinite(cost) and cost >= 0:
                    call['cost_usd'] = cost
                    self.committed_usd += cost - estimate
                for attr, key in [('prompt_tokens', 'input_tokens'), ('completion_tokens', 'output_tokens')]:
                    value = getattr(usage, attr, None)
                    if type(value) is int and value >= 0:
                        call[key] = value
                returned = getattr(response, 'model', None)
                if returned is not None:
                    try:
                        identity = model_identity(returned)
                    except ValueError as exc:
                        raise RuntimeError('Unrecognized provider model ID') from exc
                    call['returned'] = returned
                    if identity != model_identity(model):
                        raise RuntimeError('OpenRouter returned a different model')
                elif schema:
                    raise RuntimeError('Missing OpenRouter model ID')
                try:
                    content = response.choices[0].message.content
                    if call.get('output_tokens', 0) > self.settings.max_output_tokens:
                        self.billing_blocked = True
                        raise ModelOutputError('Reported completion exceeds requested limit', raw_output=content)
                    if not isinstance(content, str):
                        raise ModelOutputError('Model returned empty or non-text content')
                    try:
                        result = parse_json(content)
                    except (ValueError, RecursionError) as exc:
                        raise ModelOutputError('Malformed JSON or duplicate key', raw_output=content) from exc
                    if schema and not Draft202012Validator(schema).is_valid(result):
                        raise ModelOutputError('Response failed the requested schema', raw_output=content)
                    if schema and (call['cost_usd'] is None or call['cost_usd'] > estimate
                                   or 'input_tokens' not in call or 'output_tokens' not in call):
                        self.billing_blocked = True
                        raise RequestBudgetExceeded('Provider receipt is incomplete or outside the reservation')
                    return result
                except (IndexError, AttributeError) as exc:
                    raise ModelOutputError('Model returned no usable content') from exc
            except (AuthenticationError, PermissionDeniedError):
                self.billing_blocked = True
                raise
            except (APIConnectionError, APITimeoutError, RateLimitError, InternalServerError):
                if schema:
                    # No receipt: a retry could pay twice for the same generation.
                    self.billing_blocked = True
                    raise
                if attempt == 2:
                    raise
            finally:
                if schema and (call['cost_usd'] is None or call['cost_usd'] > estimate
                               or 'input_tokens' not in call or 'output_tokens' not in call):
                    self.billing_blocked = True
                async with self.lock:
                    self.in_flight -= 1
                    self.lock.notify_all()
            await asyncio.sleep((2 ** attempt) + random.random())
