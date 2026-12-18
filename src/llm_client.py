import asyncio
import json
import random
from openai import AsyncOpenAI, APIConnectionError, APITimeoutError, RateLimitError, InternalServerError
from .errors import ModelOutputError, RequestBudgetExceeded


class OpenRouterProvider:
    def __init__(self, settings):
        self.settings = settings
        self.client = AsyncOpenAI(api_key=settings.api_key, base_url=settings.base_url, max_retries=0, timeout=settings.timeout)
        self.lock = asyncio.Lock()
        self.semaphore = asyncio.Semaphore(settings.concurrency)
        self.requests = 0

    async def generate(self, role, messages, schema, evaluator=False):
        for attempt in range(3):
            async with self.lock:
                if self.requests >= self.settings.max_api_attempts:
                    raise RequestBudgetExceeded('Global API request budget exhausted')
                self.requests += 1
            try:
                async with self.semaphore:
                    response = await self.client.chat.completions.create(
                        model=self.settings.evaluator_model if evaluator else self.settings.model,
                        messages=messages, response_format={'type': 'json_schema', 'json_schema': {'name': 'tribunal_output', 'strict': True, 'schema': schema}},
                        max_tokens=self.settings.max_output_tokens)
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
