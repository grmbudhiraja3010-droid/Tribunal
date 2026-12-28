import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADVOCATES = ('jon_snow', 'tyrion', 'daenerys', 'grey_worm')
JUDGES = ('kant', 'mill', 'arendt')
ROLES = ADVOCATES + JUDGES

# Interpretive boundaries only. Exact text and eligibility come from the
# validated private registry; no annotation is an independent premise.
_BOUNDARIES = {
    'F11': ('Daenerys', 'command', 'claimed throne; commanded Drogon, Unsullied and Dothraki',
            'universal obedience, guards, lawful title, Jon commanding those forces, absence or collapse of institutions'),
    'F12': ('Daenerys', 'attack', 'continued after surrender; many soldiers and civilians killed',
            'exact toll, intentions, loss of public authority or certainty of recurrence'),
    'F13': ('Jon / Grey Worm', 'witness / execution', 'Jon saw destruction and Grey Worm execute surrendered soldiers under her authority',
            'exact private orders or rejection of every dissenter'),
    'F14': ('Daenerys', 'speech', 'announced plans to free other lands in the same way',
            'timetable, specific future victims, promised massacres, Jon hearing or understanding the speech'),
    'F15': ('Tyrion / Jon', 'warning / plea', 'Tyrion warned Jon; Jon asked for mercy and interpreted the answer',
            'a mercy appeal by Tyrion, an instruction to kill, certain danger, a verbatim refusal or failure of all dialogue'),
    'F16': ('Jon / Daenerys', 'encounter', 'alone; no attack on Jon, trial or warning',
            'weapon status, legal authority, absence of alternatives or institutional collapse'),
    'F17': ('Jon', 'relationships and claim', 'love, oath, competing claim repeatedly disavowed',
            'exclusive title, ambition, actual motive, whether Jon later gained power or whether unrest followed'),
    'F18': ('Daenerys', 'earlier conduct', 'liberation, fight against the dead and losses',
            'excuse for later violence, proof of motive or personal admissions by others'),
}


def evidence_map(case):
    """Join source records to scope notes without modifying the case snapshot."""
    return {fact['evidence_id']: {
        'text': fact['original_text'], 'eligible': fact['temporal_scope'] == 'at_or_before_decision'
        and fact['admissibility'] == 'admissible',
        **dict(zip(('actor', 'action', 'supports', 'does_not_establish'),
                   _BOUNDARIES[fact['evidence_id']], strict=True))}
        for fact in case.get('facts', [])}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).hexdigest()


def load_case():
    required = [ROOT / 'assets/agreed_facts.json', ROOT / 'assets/charge_sheet.md', ROOT / 'assets/original_asset_pack.md']
    if any(not path.is_file() for path in required):
        raise FileNotFoundError('Required private Tribunal case assets are missing. Obtain the authorized case asset pack and place it in assets/; see docs/architecture/ASSET_DISTRIBUTION.md.')
    facts = json.loads((ROOT / 'assets/agreed_facts.json').read_text(encoding='utf-8'))
    if [f['evidence_id'] for f in facts] != [f'F{i}' for i in range(11, 19)]:
        raise ValueError('Agreed fact registry must contain F11 through F18 in order')
    charge = (ROOT / 'assets/charge_sheet.md').read_text(encoding='utf-8')
    original = (ROOT / 'assets/original_asset_pack.md').read_text(encoding='utf-8')
    charge_match = re.search(r'(?ms)^ ASSET 01 .*?^ ASSET 02 .*?PROFILE\s*$', original)
    if not charge_match:
        raise ValueError('Original charge sheet cannot be located')
    expected_charge = re.split(r'(?m)^ ASSET 02 .*?PROFILE\s*$', charge_match.group(), maxsplit=1)[0].strip()
    if charge.strip() != expected_charge:
        raise ValueError('Extracted charge sheet no longer matches the original asset pack')
    for fact in facts:
        number = int(fact['evidence_id'][1:])
        match = re.search(rf'(?m)^{number}\.\s*(.+)$', expected_charge)
        if not match or fact['original_text'] != match.group(1).strip():
            raise ValueError('Evidence differs from original charge sheet: ' + fact['evidence_id'])
        expected_metadata = {'source_type': 'agreed_charge_sheet', 'source_reference': f'asset 01 paragraph {number}', 'verification_status': 'agreed', 'temporal_scope': 'at_or_before_decision', 'jon_knowledge_status': 'not independently established', 'admissibility': 'admissible'}
        if set(fact) != {'evidence_id', 'original_text', *expected_metadata} or any(fact.get(key) != value for key, value in expected_metadata.items()):
            raise ValueError('Evidence provenance or admissibility was modified: ' + fact['evidence_id'])
    return {'charge_sheet': charge, 'facts': facts}


def charge_sheet_template():
    """Return a fresh structured representation of the authorized case."""
    case = load_case()
    return {'document_type': 'tribunal_charge_sheet', 'case_id': 'TRB-JS-001',
            'charge_sheet': case['charge_sheet'],
            'facts': [{'evidence_id': f['evidence_id'], 'original_text': f['original_text']} for f in case['facts']]}


def accept_charge_sheet(submission=None):
    """Validate input before any model invocation; never promote new facts."""
    from .schemas import ChargeSheetInput
    if submission is None:
        submission = charge_sheet_template()
    elif isinstance(submission, (str, Path)):
        submission = json.loads(Path(submission).read_text(encoding='utf-8'))
    accepted = ChargeSheetInput.model_validate(submission)
    canonical = charge_sheet_template()
    if accepted.model_dump() != ChargeSheetInput.model_validate(canonical).model_dump():
        raise ValueError('Charge sheet differs from the authorized case or agreed facts')
    baseline = load_case()
    # The submitted text is the source of the accepted per-run registry; retain
    # the trusted provenance metadata from the canonical registry.
    registry = [{**metadata, 'original_text': fact.original_text} for metadata, fact in zip(baseline['facts'], accepted.facts)]
    return {'charge_sheet': accepted.charge_sheet, 'facts': registry}


def profile(role):
    folder = 'advocates' if role in ADVOCATES else 'judges'
    if role not in ROLES:
        raise ValueError('Unknown role')
    content = (ROOT / 'assets' / folder / (role + '.md')).read_text(encoding='utf-8')
    original = (ROOT / 'assets/original_asset_pack.md').read_text(encoding='utf-8')
    number = ROLES.index(role) + 2
    sections = re.findall(rf'(?ms)^ ASSET {number:02d} · (?:ADVOCATE|JUDGE) PROFILE\n.*?(?=^ (?:ASSET |SOURCES$))', original)
    if len(sections) != 1 or content.strip() != sections[0].strip():
        raise ValueError('Extracted role profile no longer matches the original asset pack: ' + role)
    if role in ADVOCATES:
        admission_text(content)
    else:
        first = 30 + 5 * JUDGES.index(role)
        if re.findall(r'(?m)^(\d+)\.\s', content) != [str(n) for n in range(first, first + 5)]:
            raise ValueError('Incorrect judge questions: ' + role)
    return content


def admission_text(content):
    matches = re.findall(r'(?m)^Must admit  (.+)$', content)
    if len(matches) != 1 or not matches[0].strip():
        raise ValueError('Incomplete advocate profile')
    return matches[0].strip()


def admissions(content):
    parts = re.split(r';\s+|(?<=\.)\s+', admission_text(content))
    return {f'A{i}': text for i, text in enumerate(parts, 1)}
