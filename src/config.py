import os
import math
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse
from .routing import DEFAULT_PANEL, assign_models, model_identity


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
    version: str = 'v1'
    panel: tuple[str, ...] = DEFAULT_PANEL
    max_cost_usd: float = 0.50

    @property
    def participant_models(self):
        return assign_models(self.version, self.mode, self.model, self.panel)

    def __post_init__(self):
        if self.mode == 'mock' and self.semantic_review:
            raise ValueError('Semantic review requires live mode and OPENROUTER_EVALUATOR_MODEL')
        # The frontend constructs Settings directly. Resolve .env for live mode
        # as well as for the CLI, without ever putting secrets in representations.
        if self.mode == 'live' and not self.api_key:
            resolved = type(self).from_env(self.mode, self.semantic_review, self.version)
            for name in self.__dataclass_fields__:
                if name not in ('mode', 'semantic_review'):
                    object.__setattr__(self, name, getattr(resolved, name))
        if self.mode not in ('mock', 'live') or self.concurrency < 1 or not 0 <= self.max_repairs <= 2 or not math.isfinite(self.timeout) or self.timeout <= 0 or self.max_api_attempts < 1 or self.max_output_tokens < 1:
            raise ValueError('Invalid mode, concurrency, retry, timeout, or budget configuration')
        if not math.isfinite(self.max_cost_usd) or not 0 < self.max_cost_usd <= 5:
            raise ValueError('MAX_COST_USD must be positive and within the project budget.')
        if self.semantic_review:
            model_identity(self.evaluator_model)
        object.__setattr__(self, 'panel', tuple(self.panel))
        participants = self.participant_models
        if self.semantic_review and model_identity(self.evaluator_model) in {
                model_identity(value) for value in participants.values()}:
            raise ValueError('The semantic reviewer must be distinct from every participant.')
        url = urlparse(self.base_url)
        if (url.scheme != 'https' or url.hostname != 'openrouter.ai' or url.username or url.password
                or url.port not in (None, 443) or url.query or url.fragment or url.path.rstrip('/') != '/api/v1'):
            raise ValueError('OPENROUTER_BASE_URL must use HTTPS on openrouter.ai')

    @classmethod
    def from_env(cls, mode='mock', semantic_review=False, version='v1'):
        from dotenv import load_dotenv
        if os.getenv('TRIBUNAL_HOSTED', '0') == '0' and mode == 'live':
            load_dotenv()
        api_key = os.getenv('OPENROUTER_API_KEY', '')
        model = os.getenv('OPENROUTER_MODEL', '')
        evaluator_model = os.getenv('OPENROUTER_EVALUATOR_MODEL', '')
        if mode == 'live' and (not api_key or (version == 'v1' and not model)):
            raise ValueError('OPENROUTER_API_KEY and OPENROUTER_MODEL are required for live mode')
        if semantic_review and (mode != 'live' or not evaluator_model):
            raise ValueError('Semantic review requires live mode and OPENROUTER_EVALUATOR_MODEL')
        panel = tuple(x.strip() for x in os.getenv('OPENROUTER_V2_MODELS', ','.join(DEFAULT_PANEL)).split(','))
        return cls(mode=mode, api_key=api_key, base_url=os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1'),
                     version=version, panel=panel, max_cost_usd=float(os.getenv('MAX_COST_USD', '0.50')),
                     model=model, evaluator_model=evaluator_model,
                     concurrency=int(os.getenv('MAX_CONCURRENCY', '4')),
                     max_repairs=int(os.getenv('MAX_REPAIRS', '2')),
                     timeout=float(os.getenv('REQUEST_TIMEOUT_SECONDS', '90')),
                     max_api_attempts=int(os.getenv('MAX_API_ATTEMPTS', '50')),
                     max_output_tokens=int(os.getenv('MAX_OUTPUT_TOKENS', '4000')),
                     runs_dir=Path(os.getenv('RUNS_DIR', 'runs')), semantic_review=semantic_review)
