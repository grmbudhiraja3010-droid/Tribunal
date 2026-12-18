import asyncio
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator
from pydantic import ValidationError
from src.config import Settings
from src.contract_schemas import update_contracts
from src.evidence import ADVOCATES, JUDGES, accept_charge_sheet, charge_sheet_template
from src.mock import MockProvider
from src.orchestrator import run_tribunal
from src.validators import validate


class CountingProvider(MockProvider):
    def __init__(self):
        self.calls = []

    async def generate(self, role, messages, schema, evaluator=False):
        self.calls.append(role)
        return await super().generate(role, messages, schema, evaluator)


class ChargeSheetTests(unittest.TestCase):
    def test_template_acceptance_and_fresh_registry(self):
        sheet = charge_sheet_template()
        case = accept_charge_sheet(sheet)
        self.assertEqual([f['original_text'] for f in case['facts']], [f['original_text'] for f in sheet['facts']])
        case['facts'][0]['original_text'] = 'local mutation'
        self.assertNotEqual(accept_charge_sheet(sheet)['facts'][0]['original_text'], 'local mutation')

    def test_registry_provenance_cannot_be_silently_changed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / 'assets'
            target.mkdir()
            for name in ('original_asset_pack.md', 'charge_sheet.md', 'agreed_facts.json'):
                (target / name).write_bytes((Path('assets') / name).read_bytes())
            registry_path = target / 'agreed_facts.json'
            registry = json.loads(registry_path.read_text(encoding='utf-8'))
            registry[0]['jon_knowledge_status'] = 'certain'
            registry_path.write_text(json.dumps(registry), encoding='utf-8')
            with patch('src.evidence.ROOT', root):
                with self.assertRaises(ValueError):
                    charge_sheet_template()

    def test_invalid_inputs_never_reach_any_provider(self):
        original = charge_sheet_template()
        altered = deepcopy(original)
        altered['facts'][0]['original_text'] += ' invented detail'
        wrong_case = deepcopy(original)
        wrong_case['case_id'] = 'OTHER'
        changed_charge = deepcopy(original)
        changed_charge['charge_sheet'] += ' invented detail'
        removed = deepcopy(original)
        removed['facts'].pop()
        for submitted in (altered, wrong_case, changed_charge, removed, {'run_id': 'old-result', 'status': 'completed'}):
            with self.subTest(submitted_type=list(submitted)):
                provider = CountingProvider()
                with tempfile.TemporaryDirectory() as tmp:
                    with self.assertRaises((ValueError, ValidationError)):
                        asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp)), provider, charge_sheet=submitted))
                    self.assertEqual(provider.calls, [])
                    self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_file_submission_and_completed_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'input.json'
            path.write_text(json.dumps(charge_sheet_template()), encoding='utf-8')
            result = asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp) / 'runs'), charge_sheet=path))
            self.assertEqual(result.execution_state, 'COMPLETED')
            self.assertEqual(set(result.agent_states), set(ADVOCATES + JUDGES))
            self.assertEqual(set(result.agent_states.values()), {'COMPLETED'})
            manifest = json.loads((Path(result.audit['run_directory']) / 'manifest.json').read_text(encoding='utf-8'))
            self.assertEqual(manifest['execution_state'], 'COMPLETED')

    def test_running_state_is_checkpointed_before_agent_calls(self):
        class Inspecting(CountingProvider):
            def __init__(self, root):
                super().__init__()
                self.root = root
            async def generate(self, role, messages, schema, evaluator=False):
                manifests = list(self.root.glob('*/manifest.json'))
                state = json.loads(manifests[0].read_text(encoding='utf-8'))
                assert state['execution_state'] == 'RUNNING'
                assert state['agent_states'][role] == 'RUNNING'
                return await super().generate(role, messages, schema, evaluator)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            provider = Inspecting(root)
            result = asyncio.run(run_tribunal(Settings(runs_dir=root), provider))
            self.assertEqual(result.execution_state, 'COMPLETED')
            self.assertEqual(len(provider.calls), 7)

    def test_failed_advocate_and_partial_judge_are_explicit(self):
        class Failing(MockProvider):
            def __init__(self, role): self.role = role
            async def generate(self, role, messages, schema, evaluator=False):
                if role == self.role: return {}
                return await super().generate(role, messages, schema, evaluator)
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings(runs_dir=Path(tmp))
            failed = asyncio.run(run_tribunal(settings, Failing('jon_snow')))
            self.assertEqual(failed.execution_state, 'FAILED')
            self.assertEqual(failed.agent_states['jon_snow'], 'FAILED')
            self.assertTrue(all(failed.agent_states[r] == 'SKIPPED' for r in JUDGES))
            self.assertFalse(failed.judges)
            partial = asyncio.run(run_tribunal(settings, Failing('mill')))
            self.assertEqual(partial.execution_state, 'PARTIAL_FAILURE')
            self.assertEqual(partial.agent_states['mill'], 'FAILED')
            self.assertNotIn('mill', partial.judges)
            self.assertEqual(set(partial.judges), {'kant', 'arendt'})

    def test_live_failure_never_substitutes_mock(self):
        class OfflineFailure:
            async def generate(self, *args, **kwargs): raise RuntimeError('offline simulated failure')
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings(mode='live', api_key='synthetic-key', model='synthetic/model', runs_dir=Path(tmp))
            result = asyncio.run(run_tribunal(settings, OfflineFailure()))
            self.assertEqual(result.execution_state, 'FAILED')
            self.assertEqual(result.advocates, {})
            self.assertEqual(result.judges, {})


class ContractSchemaTests(unittest.TestCase):
    def test_contracts_match_generator(self):
        with tempfile.TemporaryDirectory() as tmp:
            update_contracts(tmp)
            for name in ('advocate', 'judge', 'validation', 'charge_sheet'):
                expected = json.loads((Path('contracts') / (name + '_schema.json')).read_text(encoding='utf-8'))
                actual = json.loads((Path(tmp) / (name + '_schema.json')).read_text(encoding='utf-8'))
                self.assertEqual(expected, actual, name)

    def test_standalone_json_schema_checks_match_runtime_rules(self):
        contracts = Path('contracts')
        advocate = asyncio.run(MockProvider().generate('jon_snow', [], {}))
        judge = asyncio.run(MockProvider().generate('kant', [], {}))
        a = Draft202012Validator(json.loads((contracts / 'advocate_schema.json').read_text(encoding='utf-8')))
        j = Draft202012Validator(json.loads((contracts / 'judge_schema.json').read_text(encoding='utf-8')))
        self.assertTrue(a.is_valid(advocate))
        self.assertTrue(j.is_valid(judge))
        altered = deepcopy(advocate)
        altered['arguments'][0]['evidence_ids'] = ['F99']
        self.assertFalse(a.is_valid(altered))
        altered = deepcopy(advocate)
        altered['closing'] = 'word ' * 121
        self.assertFalse(a.is_valid(altered))
        altered = deepcopy(advocate)
        altered['audit']['claims'][0]['evidence_ids'] = []
        self.assertFalse(a.is_valid(altered))
        altered = deepcopy(judge)
        del altered['audit']['question_answers']['30']
        self.assertFalse(j.is_valid(altered))
        altered = deepcopy(advocate)
        altered['audit']['claims'].append({'text': 'Restraint might have failed.', 'kind': 'COUNTERFACTUAL', 'evidence_ids': ['F11']})
        altered['audit']['alternatives'] = []
        self.assertFalse(a.is_valid(altered))
        _, issues = validate('jon_snow', altered, {f'F{i}' for i in range(11, 19)})
        self.assertIn('missing_counterfactual_analysis', {issue.code for issue in issues})
