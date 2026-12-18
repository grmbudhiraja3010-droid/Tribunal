"""Generate additional standard JSON Schema controls from case and role rules.

The original inline schema shapes remain stable for existing clients. The
allOf constraints are interpreted by conforming JSON Schema validators.
Semantic support and factual entailment require separate assessment.
"""
import json
from pathlib import Path
from .evidence import ROOT, load_case
from .schemas import Advocate, Judge, Validation, ChargeSheetInput


def constraints(kind):
    evidence_ids = [item['evidence_id'] for item in load_case()['facts']]
    cited_items = {'properties': {'evidence_ids': {'items': {'enum': evidence_ids}}}}
    claim = {'allOf': [cited_items, {'if': {'properties': {'kind': {'enum': ['FACT', 'INFERENCE', 'PREDICTION', 'COUNTERFACTUAL']}}, 'required': ['kind']}, 'then': {'properties': {'evidence_ids': {'minItems': 1}}}}]}
    audit = {'properties': {'claims': {'items': claim}, 'alternatives': {'items': cited_items}},
             'allOf': [{'if': {'properties': {'claims': {'contains': {'properties': {'kind': {'const': 'COUNTERFACTUAL'}}, 'required': ['kind']}}}, 'required': ['claims']},
                        'then': {'properties': {'alternatives': {'minItems': 1}}}}]}
    point_key = 'arguments' if kind == 'advocate' else 'reasons'
    base = {'properties': {point_key: {'items': cited_items}, 'audit': audit}}
    rules = [base]
    if kind == 'advocate':
        rules.append({'properties': {'position': {'pattern': r'^\s*[^.!?]+[.!?]*\s*$'}, 'closing': {'pattern': r'^\s*(?:\S+\s+){0,119}\S+\s*$'}, 'audit': {'properties': {'admissions_addressed': {'minItems': 1}}}}})
    else:
        rules.append({'properties': {'audit': {'properties': {'argument_references': {'allOf': [{'contains': {'const': role}} for role in ('jon_snow', 'tyrion', 'daenerys', 'grey_worm')]}}}}})
        for role, first in (('kant', 30), ('mill', 35), ('arendt', 40)):
            qrules = [{'anyOf': [{'required': [str(n)]}, {'required': [f'Q{n}']}]} for n in range(first, first + 5)]
            rules.append({'if': {'properties': {'role_id': {'const': role}}, 'required': ['role_id']}, 'then': {'properties': {'audit': {'properties': {'question_answers': {'allOf': qrules}}}}}})
        rules.append({'if': {'properties': {'role_id': {'const': 'mill'}}, 'required': ['role_id']}, 'then': {'properties': {'audit': {'properties': {'alternatives': {'minItems': 1}}}}}})
    return rules


def update_contracts(directory=None):
    root = Path(directory) if directory else ROOT / 'contracts'
    for kind, model in (('advocate', Advocate), ('judge', Judge), ('validation', Validation), ('charge_sheet', ChargeSheetInput)):
        path = root / f'{kind}_schema.json'
        generated = model.model_json_schema()
        definitions = generated.pop('$defs', {})
        def inline(node):
            if isinstance(node, list):
                return [inline(value) for value in node]
            if not isinstance(node, dict):
                return node
            if '$ref' in node:
                name = node['$ref'].rsplit('/', 1)[-1]
                return {**inline(definitions[name]), **inline({k: v for k, v in node.items() if k != '$ref'})}
            return {key: inline(value) for key, value in node.items()}
        schema = inline(generated)
        schema['$schema'] = 'https://json-schema.org/draft/2020-12/schema'
        if kind in ('advocate', 'judge'):
            schema['allOf'] = constraints(kind)
        path.write_text(json.dumps(schema, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    update_contracts()
