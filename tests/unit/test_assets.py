import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class AssetTests(unittest.TestCase):
    def test_agreed_facts_are_exact_original_text(self):
        original = (ROOT / 'assets/original_asset_pack.md').read_text(encoding='utf-8')
        facts = json.loads((ROOT / 'assets/agreed_facts.json').read_text(encoding='utf-8'))
        self.assertEqual([item['evidence_id'] for item in facts], [f'F{i}' for i in range(11, 19)])
        for number, fact in enumerate(facts, 11):
            self.assertEqual(fact['original_text'], re.search(rf'(?m)^{number}\.\s*(.+)$', original).group(1).strip())

    def test_contract_json_is_parseable(self):
        for name in ('example_run.json', 'advocate_schema.json', 'judge_schema.json', 'validation_schema.json'):
            with self.subTest(name=name):
                json.loads((ROOT / 'contracts' / name).read_text(encoding='utf-8'))

    def test_original_profiles_are_preserved(self):
        original = (ROOT / 'assets/original_asset_pack.md').read_text(encoding='utf-8')
        for folder, roles in (('advocates', ('jon_snow', 'tyrion', 'daenerys', 'grey_worm')), ('judges', ('kant', 'mill', 'arendt'))):
            for role in roles:
                self.assertIn((ROOT / 'assets' / folder / (role + '.md')).read_text(encoding='utf-8').strip(), original)


if __name__ == '__main__':
    unittest.main()
