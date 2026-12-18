import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse


@dataclass(frozen=True)
class Settings:
    mode: str = 'mock'
    api_key: str = field(default='', repr=False)
    base_url: str = 'https://openrouter.ai/api/v1'
    model: str = ''
    evaluator_model: str = ''
    concurrency: int = 4
    max_repairs: int = 2
    timeout: float = 90
    max_api_attempts: int = 50
    max_output_tokens: int = 4000
    runs_dir: Path = Path('runs')
    semantic_review: bool = False

    def __post_init__(self):
        if self.mode == 'mock' and self.semantic_review:
            raise ValueError('Semantic review requires live mode and OPENROUTER_EVALUATOR_MODEL')
        # The frontend constructs Settings directly. Resolve .env for live mode
        # as well as for the CLI, without ever putting secrets in representations.
        if self.mode == 'live' and (not self.api_key or not self.model or (self.semantic_review and not self.evaluator_model)):
            resolved = type(self).from_env(self.mode, self.semantic_review)
            for name in self.__dataclass_fields__:
                if name not in ('mode', 'semantic_review'):
                    object.__setattr__(self, name, getattr(resolved, name))
        if self.mode not in ('mock', 'live') or self.concurrency < 1 or not 0 <= self.max_repairs <= 2 or self.timeout <= 0 or self.max_api_attempts < 1 or self.max_output_tokens < 1:
            raise ValueError('Invalid mode, concurrency, retry, timeout, or budget configuration')
        url = urlparse(self.base_url)
        if url.scheme != 'https' or url.hostname != 'openrouter.ai' or url.username or url.password or url.port not in (None, 443):
            raise ValueError('OPENROUTER_BASE_URL must use HTTPS on openrouter.ai')

    @classmethod
    def from_env(cls, mode='mock', semantic_review=False):
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv('OPENROUTER_API_KEY', '')
        model = os.getenv('OPENROUTER_MODEL', '')
        evaluator_model = os.getenv('OPENROUTER_EVALUATOR_MODEL', '')
        if mode == 'live' and (not api_key or not model):
            raise ValueError('OPENROUTER_API_KEY and OPENROUTER_MODEL are required for live mode')
        if semantic_review and (mode != 'live' or not evaluator_model):
            raise ValueError('Semantic review requires live mode and OPENROUTER_EVALUATOR_MODEL')
        result = cls(mode=mode, api_key=api_key, base_url=os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1'),
                     model=model, evaluator_model=evaluator_model,
                     concurrency=int(os.getenv('MAX_CONCURRENCY', '4')),
                     max_repairs=int(os.getenv('MAX_REPAIRS', '2')),
                     timeout=float(os.getenv('REQUEST_TIMEOUT_SECONDS', '90')),
                     max_api_attempts=int(os.getenv('MAX_API_ATTEMPTS', '50')),
                     max_output_tokens=int(os.getenv('MAX_OUTPUT_TOKENS', '4000')),
                     runs_dir=Path(os.getenv('RUNS_DIR', 'runs')), semantic_review=semantic_review)
        if result.concurrency < 1 or not 0 <= result.max_repairs <= 2 or result.timeout <= 0 or result.max_api_attempts < 1 or result.max_output_tokens < 1:
            raise ValueError('Invalid concurrency, retry, timeout, or budget configuration')
        if mode == 'live' and (not result.api_key or not result.model):
            raise ValueError('OPENROUTER_API_KEY and OPENROUTER_MODEL are required for live mode')
        if semantic_review and (mode != 'live' or not result.evaluator_model):
            raise ValueError('Semantic review requires live mode and OPENROUTER_EVALUATOR_MODEL')
        return result
