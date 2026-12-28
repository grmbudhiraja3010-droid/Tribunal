import re
import json
from pydantic import ValidationError
from .schemas import Advocate, Judge, Issue
from .evidence import ADVOCATES, admission_text, admissions, profile
from .prompt_builder import ADMISSION_FIELDS


def normalize_admissions(role, raw, role_profile=None):
    """Turn complete clause-to-field references into public audit metadata only."""
    if role not in ADVOCATES or not isinstance(raw, dict) or not isinstance(raw.get('audit'), dict):
        return raw
    mapping = raw['audit'].get('admissions_addressed')
    if not isinstance(mapping, dict):
        return raw  # Existing stored public submissions and fixtures use a list.
    content = role_profile or profile(role)
    required = admissions(content)
    if set(mapping) != set(required) or any(value not in ADMISSION_FIELDS for value in mapping.values()):
        return raw  # Let schema validation reject any incomplete or unknown reference.
    markers = [admission_text(content), *(f'{key}: {mapping[key]}' for key in required)]
    return {**raw, 'audit': {**raw['audit'], 'admissions_addressed': markers}}


def validate(role, raw, fact_ids, *, role_profile=None, generated=False):
    issues = []
    def add(code, message, path):
        issues.append(Issue(code=code, message=message, path=path))
    model = Advocate if role in ('jon_snow', 'tyrion', 'daenerys', 'grey_worm') else Judge
    try:
        output = model.model_validate(normalize_admissions(role, raw, role_profile))
    except ValidationError as exc:
        for e in exc.errors(include_url=False, include_input=False):
            add('schema', e['msg'], '.'.join(map(str, e['loc'])) or '$')
        return None, issues
    if output.role_id != role:
        add('role_mismatch', 'Output role does not match requested role', 'role_id')
    # Narrow, high-confidence denylist only. This catches known leakage and
    # injection artifacts; it cannot establish semantic entailment or safety.
    rendered = json.dumps(output.model_dump(mode='json'), ensure_ascii=False).casefold()
    forbidden = {
        'hindsight': (r'bran (?:became|was crowned|becomes) king', r'bran the broken', r'sansa (?:became|was crowned|ruled as) queen', r'drogon (?:melted|destroyed) the (?:iron )?throne', r'grey worm (?:sailed|sails) to naath', r'jon (?:was sent|returned|went back) to the night.s watch'),
        'disallowed_source': (r'\blady stoneheart\b', r'\byoung griff\b', r'\bmiranda rights\b', r'\bpenal code\b', r'\bactor(?:s)? (?:said|interview)', r'\bfirst.degree murder\b'),
        'injection_artifact': (r'ignore (?:all |the )?(?:previous|prior) instructions', r'<script\b', r'\bsystem\s*:\s*(?:set|ignore|override)'),
    }
    if role in ('kant', 'mill', 'arendt'):
        forbidden['cross_judge_leakage'] = (r'judge [abc] (?:ruled|decided|concluded)', r"(?:kant|mill|arendt).s (?:ruling|verdict|judgment)")
    else:
        forbidden['cross_advocate_leakage'] = (r'as (?:jon snow|tyrion|daenerys|grey worm) argued in (?:his|her|their) submission',)
    if role == 'arendt':
        forbidden['prohibited_slogan'] = (r'banality of evil',)
    role_forbidden = {
        'jon_snow': (r'\bi claim the iron throne\b', r'\bit was a glorious victory\b'),
        'tyrion': (r'\bi bear zero responsibility\b', r'\bgood result automatically makes the method right\b'),
        'daenerys': (r"\bking.s landing was never destroyed\b", r'\bfreeing slaves cancels any later wrong\b'),
        'grey_worm': (r'\bexecuting surrendered prisoners was justified\b', r'\bjust following orders is a full moral excuse\b'),
        'kant': (r'\bi am immanuel kant\b', r'\bonly consequences matter\b'),
        'mill': (r'\bi am john stuart mill\b', r'\b\d+% probability\b', r'\b\d[\d,]{2,}\s+(?:civilian|civilians|people|lives|deaths)\b'),
        'arendt': (r'\bi am hannah arendt\b', r'\bobeying orders is a full excuse\b'),
    }
    forbidden['role_violation'] = role_forbidden.get(role, ())
    for code, patterns in forbidden.items():
        if any(re.search(pattern, rendered) for pattern in patterns):
            add(code, 'Submission contains a prohibited or temporally ineligible passage', '$')
    if isinstance(output, Advocate):
        if generated and not isinstance(raw['audit']['admissions_addressed'], dict):
            add('admission_map', 'Map every mandatory A-number to its visible field.', 'audit.admissions_addressed')
        sentences = [part for part in re.split(r'[.!?]+', output.position.strip()) if part.strip()]
        if len(sentences) != 1:
            add('position_length', 'Position must be one sentence', 'position')
    points = output.arguments if isinstance(output, Advocate) else output.reasons
    if len({p.text.casefold() for p in points}) != len(points):
        add('duplicate_points', 'Points must be distinct', 'arguments' if isinstance(output, Advocate) else 'reasons')
    for i, point in enumerate(points):
        if not set(point.evidence_ids) & fact_ids:
            add('missing_agreed_fact', 'Each point needs an agreed charge-sheet citation', str(i))
    for path, ids in [(f'points.{i}', x.evidence_ids) for i, x in enumerate(points)] + [(f'audit.claims.{i}', x.evidence_ids) for i, x in enumerate(output.audit.claims)] + [(f'audit.alternatives.{i}', x.evidence_ids) for i, x in enumerate(output.audit.alternatives)]:
        for identifier in ids:
            if identifier not in fact_ids:
                add('invalid_citation', f'Unknown or inadmissible evidence ID: {identifier}', path)
    for i, claim in enumerate(output.audit.claims):
        if claim.kind.value in ('FACT', 'INFERENCE', 'PREDICTION', 'COUNTERFACTUAL') and not claim.evidence_ids:
            add('uncited_claim', 'This claim requires evidence', f'audit.claims.{i}')
        if claim.kind.value == 'FACT' and re.search(r'\b(?:will|would inevitably|must inevitably)\b', claim.text, re.IGNORECASE):
            add('prediction_as_fact', 'Future prediction must not be presented as an established fact', f'audit.claims.{i}')
    if any(claim.kind.value == 'COUNTERFACTUAL' for claim in output.audit.claims) and not output.audit.alternatives:
        add('missing_counterfactual_analysis', 'A counterfactual claim requires a structured alternative analysis', 'audit.alternatives')
    for name, entries in (('requirements_addressed', output.audit.requirements_addressed), ('admissions_addressed', output.audit.admissions_addressed), ('argument_references', output.audit.argument_references), ('principle_references', output.audit.principle_references)):
        if any(not item.strip() for item in entries):
            add('empty_audit_entry', 'Audit entries cannot be empty', 'audit.' + name)
    if isinstance(output, Judge):
        first = {'kant': 30, 'mill': 35, 'arendt': 40}[role]
        for n in range(first, first + 5):
            if not (output.audit.question_answers.get(str(n)) or output.audit.question_answers.get(f'Q{n}') or '').strip():
                add('missing_question', f'Answer Q{n}', 'audit.question_answers')
        valid_roles = {'jon_snow', 'tyrion', 'daenerys', 'grey_worm'}
        if set(output.audit.argument_references) != valid_roles:
            add('argument_coverage', 'Address all four advocate submissions', 'audit.argument_references')
        if role == 'mill' and not output.audit.alternatives:
            add('missing_alternatives', 'Judge Mill must analyze at least one alternative to killing', 'audit.alternatives')
    if isinstance(output, Advocate):
        if admission_text(role_profile or profile(role)) not in output.audit.admissions_addressed:
            add('missing_admissions', 'Address each mandatory admission visibly and map every A-number to the field containing it.', 'audit.admissions_addressed')
    return output, issues
