import os
import unittest
from unittest.mock import patch

from src.config import Settings


class ConfigTests(unittest.TestCase):
    def test_frontend_style_live_settings_load_env_and_hide_secret(self):
        values = {'OPENROUTER_API_KEY': 'test-secret-only', 'OPENROUTER_MODEL': 'test/model',
                  'OPENROUTER_EVALUATOR_MODEL': 'test/evaluator',
                  'OPENROUTER_BASE_URL': 'https://openrouter.ai/api/v1', 'MAX_REPAIRS': '1'}
        with patch.dict(os.environ, values, clear=False):
            settings = Settings(mode='live', semantic_review=True)
        self.assertEqual(settings.model, 'test/model')
        self.assertEqual(settings.evaluator_model, 'test/evaluator')
        self.assertEqual(settings.max_repairs, 1)
        self.assertNotIn('test-secret-only', repr(settings))

    def test_untrusted_openrouter_host_cannot_receive_credentials(self):
        with self.assertRaises(ValueError):
            Settings(mode='live', api_key='test-secret-only', model='test/model', base_url='https://example.org/api/v1')
