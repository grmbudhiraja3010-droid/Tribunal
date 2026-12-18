import asyncio
import unittest

from src.mock import MockProvider
from src.validators import validate


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.provider = MockProvider()
        self.facts = {f'F{i}' for i in range(11, 19)}

    def test_unknown_citation_rejected(self):
        output = asyncio.run(self.provider.generate('jon_snow', [], {}))
        output['arguments'][0]['evidence_ids'] = ['F999']
        _, issues = validate('jon_snow', output, self.facts)
        self.assertIn('invalid_citation', {issue.code for issue in issues})

    def test_required_judge_question_cannot_be_omitted(self):
        output = asyncio.run(self.provider.generate('kant', [], {}))
        del output['audit']['question_answers']['34']
        _, issues = validate('kant', output, self.facts)
        self.assertIn('missing_question', {issue.code for issue in issues})

    def test_no_verdict_is_preselected(self):
        output = asyncio.run(self.provider.generate('mill', [], {}))
        for verdict in ('JUSTIFIED', 'NOT JUSTIFIED'):
            output['verdict'] = verdict
            _, issues = validate('mill', output, self.facts)
            self.assertEqual([], issues)

    def test_closing_word_limit(self):
        output = asyncio.run(self.provider.generate('jon_snow', [], {}))
        output['closing'] = 'word ' * 121
        _, issues = validate('jon_snow', output, self.facts)
        self.assertIn('schema', {issue.code for issue in issues})


if __name__ == '__main__':
    unittest.main()
