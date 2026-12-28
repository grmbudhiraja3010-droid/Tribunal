import asyncio
import json
import math
import random
import httpx
from openai import AsyncOpenAI, APIConnectionError, APITimeoutError, RateLimitError, InternalServerError
from .errors import ModelOutputError, RequestBudgetExceeded
from .routing import model_identity


class OpenRouterProvider:
    def __init__(self, settings):
        self.settings = settings
        self.client = AsyncOpenAI(api_key=settings.api_key, base_url=settings.base_url, max_retries=0,
                                  timeout=settings.timeout, http_client=httpx.AsyncClient(
                                      follow_redirects=False, trust_env=False, timeout=settings.timeout))
        self.lock = asyncio.Lock()
        self.semaphore = asyncio.Semaphore(settings.concurrency)
        self.requests = 0
        self.calls = []
        self.committed_usd = 0.0

    def usage_summary(self):
        def total(field):
            if not self.calls or any(call.get(field) is None for call in self.calls):
                return None
            return round(sum(call[field] for call in self.calls), 10)

        return {'requests': self.requests, 'cost_usd': total('cost_usd'),
                'input_tokens': total('input_tokens'), 'output_tokens': total('output_tokens'),
                'max_cost_usd': self.settings.max_cost_usd,
                'reported_plus_reserved_usd': round(self.committed_usd, 10), 'calls': list(self.calls)}

    async def generate(self, role, messages, schema, evaluator=False):
        model = self.settings.evaluator_model if evaluator else self.settings.participant_models[role]
        # USD per million tokens. Use bytes plus overhead for a conservative local
        # estimate. An unknown charge keeps its reservation, even after timeout.
        rates = {'prompt': 1.5, 'completion': 9} if evaluator else {'prompt': 0.4, 'completion': 2}
        size = len(json.dumps([messages, schema], ensure_ascii=False).encode('utf-8')) + 1024
        estimate = (size * rates['prompt'] + self.settings.max_output_tokens * rates['completion']) / 1_000_000
        for attempt in range(3):
            async with self.lock:
                if (self.requests >= self.settings.max_api_attempts or
                        self.committed_usd + estimate > self.settings.max_cost_usd):
                    raise RequestBudgetExceeded('Global API request budget exhausted')
                self.requests += 1
                self.committed_usd += estimate
                call = {'role': role, 'evaluator': evaluator, 'requested': model,
                        'reserved_usd': estimate, 'returned': None, 'cost_usd': None}
                self.calls.append(call)
            try:
                async with self.semaphore:
                    response = await self.client.chat.completions.create(
                        model=model,
                        messages=messages, response_format={'type': 'json_schema', 'json_schema': {'name': 'tribunal_output', 'strict': True, 'schema': schema}},
                        extra_body={'provider': {'allow_fallbacks': False, 'require_parameters': True,
                                                 'max_price': rates}},
                        max_tokens=self.settings.max_output_tokens)
                usage = getattr(response, 'usage', None)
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
                    if not isinstance(content, str):
                        raise ModelOutputError('Model returned empty or non-text content')
                    return json.loads(content)
                except (IndexError, AttributeError) as exc:
                    raise ModelOutputError('Model returned no usable content') from exc
                except json.JSONDecodeError as exc:
                    raise ModelOutputError('Model returned malformed JSON', raw_output=content) from exc
            except (APIConnectionError, APITimeoutError, RateLimitError, InternalServerError):
                if attempt == 2:
                    raise
                await asyncio.sleep((2 ** attempt) + random.random())
