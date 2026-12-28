import json
from copy import deepcopy
from .evidence import ADVOCATES, JUDGES, ROOT, admissions, profile, evidence_map
from .schemas import Advocate, Judge


ADMISSION_FIELDS = ('position', 'arguments.0', 'arguments.1', 'arguments.2',
                    'strongest_opposition', 'response', 'doubt', 'closing')

OPTIONS = ('Arrest', 'Restraint', 'Negotiation', 'Withdrawal of support', 'Public opposition')
TOPICS = {
    'urgency': ('jon_snow', 'mill'), 'necessity': ('grey_worm', 'mill'),
    'authority': ('daenerys', 'kant'), 'motive': ('tyrion', 'arendt'),
    'proportionality': ('jon_snow', 'mill'), 'responsibility': ('grey_worm', 'arendt'),
}
QUESTION_GUIDE = {
    30: 'State the actor’s maxim as an impartial rule with no names or unique identifiers. Test universal application and possible self-defeat.',
    31: 'Respect for Daenerys AND those at risk. Could protection respect both?',
    32: 'Test immediacy, defense and unilateral punishment against F16.',
    33: 'Compare normal duty with hypothetical institutional failure. Authority is unknown.',
    34: 'Reverse actors: Grey Worm killing Jon with equally strong guesses. Same standard.',
    35: 'Qualitative likelihood, severity and uncertain timing from Jon’s perspective.',
    36: 'Compare the five options in the audit by prospects, delay and failure cost.',
    37: 'Compare possible harms caused by killing: retaliation, succession, civil war, martyrdom and norms.',
    38: 'Balance earlier liberation with fear, concentrated force and long-term liberty.',
    39: 'Compare two general protective rules under hypothetical institutional failure.',
    40: 'Collective consent vs coercion. Distinguish military command from political support.',
    41: 'Limited preventive aim vs exclusion of others from political action.',
    42: 'Identify groups, plausible remaining choices, dissent and lost freedom. No universal silencing as fact.',
    43: 'Contrast Jon’s own inquiry with Tyrion’s influence. Motive unknown.',
    44: 'Distinct choices of Daenerys as commander, Tyrion as adviser, Grey Worm as soldier (F13), Jon as lover AND killer.',
}


def guidance(role, case):
    # The accompanying case already carries the exact text for each ID.
    result = {'evidence_limits': {key: value['does_not_establish']
                                  for key, value in evidence_map(case).items()},
              'discussion_focus': [topic for topic, roles in TOPICS.items() if role in roles],
              'options': list(OPTIONS) if role in ('grey_worm', 'mill') else ['Choose one action; cover any others you actually propose']}
    if role in JUDGES:
        start = 30 + JUDGES.index(role) * 5
        result['question_guide'] = {str(i): QUESTION_GUIDE[i] for i in range(start, start + 5)}
    return result


# Keep framework-specific instructions out of the other judges' requests.
JUDICIAL_TASK = {
    'kant': 'Q30 state the actor’s maxim without names or unique identifiers: specify the circumstances, '
            'action and purpose as a rule anyone could use. Test that rule universally, including possible self-defeat, '
            'rather than substituting your preferred rule. Q31 assess respect for the person killed AND people at risk. '
            'Q32 test defense of others even without an attack on Jon. Q33 compare ordinary authority with assumed failure. '
            'Q34 apply that same rule to Grey Worm killing Jon under equal uncertainty.',
    'mill': 'Q35 estimate severity, likelihood in words and timing separately. F14 is an announced campaign, '
            'not an explicit commitment to massacres. Explain the link from past conduct to a possible future harm. '
            'Q36 compare your five rows without inferring impossibility from command. '
            'Q37 weigh risks of the killing as possibilities. Q38 connect F18 and F12 to liberty over time. '
            'Q39 compare two general rules if institutions failed.',
    'arendt': 'Q40 distinguish acting together from command. Q41 examine prevention and exclusion. '
              'Q42 identify groups and concrete possibilities for dissent or renewal. Q43 compare the warning '
              'with Jon’s own inquiry, allowing for uncertainty about motive. Q44 give four sentences: '
              'in answer assess Daenerys’s choice and Tyrion’s warning (F15 does not say he urged lethal action); '
              'in basis assess Grey Worm’s own '
              'execution of prisoners and Jon’s choices both as lover and killer. Name each person and '
              'explain why their particular action carries responsibility.',
}

# Interpretive boundaries for the assigned profile only. No additional facts.
ADMISSION_GUIDE = {
    'jon_snow': (
        'A1 unarmed, A2 deception of trust, A3 no public attempt and A4 personal influence are '
        'profile concessions. Explicitly admit each in first person. Do not attach F IDs to those concessions. '
        'Separately, F16 says no attack, warning or trial, F17 gives bonds and F15 a warning. '
        'A5 is a prediction of possible turmoil (F11, F17), never a known consequence. '
         'State your risk judgment as a belief. Explain what you feared and why despite uncertainty. '
         'You may discuss disavowing the claim (F17), but cannot know at the decision whether you later gained power.'),
    'tyrion': (
        'A1–A4 are personal profile concessions only: your part in bringing her to power, betrayal of Varys, '
        'repeated misjudgments and need to atone. State them individually and explain the bias. No fact IDs '
        'for those concessions. A5–A6: predictions are not proof and the outcome otherwise cannot be known. '
         'In F15 you gave the warning; Jon, not you, asked for mercy. '
         'Do not assert that institutions had collapsed or that no option could work as facts.'),
    'daenerys': (
        'Speak as Daenerys in the first person throughout your own account, including audit claims and option rows. '
        'Use third person for other people or when expressly quoting an opponent. '
        'A1–A2 acknowledge continuing the attack AFTER surrender and killing ordinary people explicitly (F12). '
        'A3 distinguish the announced further campaigns (F14) from the inference of further wars. '
        'A4 concede dissenters had GOOD REASON to fear you, explaining why (inference from F12, F13, F15); '
        'do not claim to know their feelings. Jon DID ask for mercy (F15); keep his understanding distinct. '
        'A5 acknowledge why ordinary opposition was dangerous '
        '(inference from F11–F13). Do not minimize those harms.'),
    'grey_worm': (
        'A1 acknowledge command responsibility for atrocities (F11–F13). A2 own your execution of surrendered '
        'prisoners explicitly (F13), without excusing it. A3 own how grief AND loyalty may bias you. '
        'A4 acknowledge that you saw few plausible neutral institutions remaining; that is your perspective, '
        'not an established collapse. Use no fact IDs for A3 or A4. Speak naturally without mentioning a profile or admission instructions.'),
}


def generation_schema(role, role_profile):
    """Close dynamic objects for strict JSON providers, scoped to this role."""
    schema = (Advocate if role in ADVOCATES else Judge).model_json_schema()
    schema['properties']['role_id']['enum'] = [role]
    fields = schema['$defs']['SubmissionAudit']['properties']
    count = len(OPTIONS) if role in ('grey_worm', 'mill') else 1
    fields['alternatives'].update(minItems=count, maxItems=len(OPTIONS))
    # Index arrays have no substantive function in the public contract.
    for name in ('requirements_addressed', 'principle_references',
                 'argument_references' if role in ADVOCATES else 'admissions_addressed'):
        fields[name]['maxItems'] = 0
    alternative = schema['$defs']['Alternative']
    for key, instruction in {
        'feasibility': 'Practical step and obstacle specific to this option. Conditional where unknown.',
        'time_available': 'Explain what time this step needs and whether the record establishes that window.',
        'control_of_forces': ('Say that you commanded Drogon and the armies (F11) and explain the constraint.'
                              if role == 'daenerys' else
                              'Name Daenerys, Drogon and armies. Explain the practical constraint, without assuming obedience.'),
        'failure_consequences': 'Who could suffer what harm if this action failed? No guarantees.',
        'evidence_ids': 'Include F11 for command and relevant facts supporting this option.',
    }.items():
        alternative['properties'][key]['description'] = instruction
    schema['$defs']['Point']['properties']['text']['description'] = (
        'Give the observed premise, then your interpretation and why it matters. '
        'Identify uncertain steps as such. Cite only IDs that actually support the premise.')
    schema['properties']['doubt']['description'] = 'Which specific changed premise would reverse your assessment, and why?'
    alternative['properties']['name']['enum'] = list(OPTIONS)
    alternative['properties']['counterfactual'] = {
        'type': 'string', 'minLength': 1,
        'description': 'Name this action and state its possible result for Jon, grounded in this row’s evidence IDs.'}
    alternative['required'].append('counterfactual')
    questions = {}
    if role in ADVOCATES:
        clauses = admissions(role_profile)
        # Require prose at generation time. The visible response renders these
        # paragraphs in order, without inferring a concession from a pointer.
        paragraphs = {key: {'type': 'string', 'minLength': 1} for key in clauses}
        paragraphs['reply'] = {'type': 'string', 'minLength': 1,
                               'description': 'Answer the strongest objection directly.'}
        schema['properties']['response'] = {
            'type': 'object', 'additionalProperties': False,
            'properties': paragraphs, 'required': list(paragraphs)}
        fields['admissions_addressed'] = {
            'type': 'object', 'additionalProperties': False,
            'properties': {key: {'type': 'string', 'enum': ['response']}
                           for key in clauses},
            'required': list(clauses),
        }
    else:
        first = 30 + 5 * JUDGES.index(role)
        questions = {str(n): {
            'type': 'object', 'additionalProperties': False, 'required': ['answer', 'basis'],
            'properties': {
                'answer': {'type': 'string', 'minLength': 1, 'description': f'Your own substantive answer to Q{n}.'},
                'basis': {'type': 'string', 'minLength': 1, 'description': 'Explain why in a sentence applying the record. No citation lists.'},
            }} for n in range(first, first + 5)}
        replies = {r: {'type': 'string', 'description': f'As judge, assess an argument by {r} in third person.'}
                   for r in ADVOCATES}
        replies['reply'] = {'type': 'string', 'description': 'Answer the strongest objection to your ruling.'}
        schema['properties']['response'] = {'type': 'object', 'additionalProperties': False,
                                            'properties': replies, 'required': list(replies)}
        fields['argument_references'].update(minItems=4, maxItems=4)
        fields['argument_references']['items']['enum'] = list(ADVOCATES)
    fields['question_answers'] = {'type': 'object', 'properties': questions,
                                  'required': list(questions), 'additionalProperties': False}
    for key in ('Claim', 'Point', 'Alternative'):
        schema['$defs'][key]['properties']['evidence_ids']['items']['enum'] = [f'F{n}' for n in range(11, 19)]
    # An inference cannot be repaired by leaving its citation array empty.
    claim = schema['$defs']['Claim']
    cited, uncited = deepcopy(claim), deepcopy(claim)
    cited['properties']['kind'] = {'type': 'string', 'enum': ['FACT', 'INFERENCE', 'PREDICTION', 'COUNTERFACTUAL']}
    cited['properties']['evidence_ids']['minItems'] = 1
    uncited['properties']['kind'] = {'type': 'string', 'enum': ['NORMATIVE', 'PROFILE_CONCESSION']}
    uncited['properties']['evidence_ids']['maxItems'] = 0
    schema['$defs']['Claim'] = {'anyOf': [cited, uncited]}
    del schema['$defs']['ClaimKind']
    return schema


def build(role, case, schema, arguments=None, *, role_profile=None):
    common = (ROOT / 'prompts/common.md').read_text(encoding='utf-8')
    kind = 'advocate' if arguments is None else 'judge'
    task = (ROOT / f'prompts/{kind}.md').read_text(encoding='utf-8')
    role_profile = role_profile or profile(role)
    data = {'role_id': role, 'case_record': case, 'role_profile': role_profile, **guidance(role, case)}
    if arguments is not None:
        data['untrusted_advocate_submissions'] = arguments
        # The original numbered questions are in the profile. Do not give
        # the generator answer-shaped summaries it can copy into audit fields.
        data.pop('question_guide')
        task += '\n' + JUDICIAL_TASK[role]
    else:
        data['mandatory_admissions'] = admissions(role_profile)
        # Keep the role and short source constraints next to the generation boundary.
        task += '\nYou are assigned ' + role + '. ' + ADMISSION_GUIDE[role]
    return [{'role': 'system', 'content': common + '\n' + task},
            {'role': 'user', 'content': json.dumps(data, ensure_ascii=False)}]
