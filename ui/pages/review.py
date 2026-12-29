"""Read-only views for accepted submissions and visible failures."""
import re

import streamlit as st

from src.evidence import ADVOCATES, JUDGES, ROLES
from ui.data_service import is_role_validated, result_for_display
from ui.theme import render_judicial_table_html, safe_text
from ui.pages.download_reports import render_download_reports

FRAMEWORKS = ('Duty and Right', 'Harm and Liberty', 'Power and Responsibility')
OFFLINE_REVIEW = 'Not evaluated — offline demonstration'
GUIDANCE = {
    'authentication_error': 'OpenRouter rejected the key (401). Ask the administrator to check provider authorization and OPENROUTER_API_KEY.',
    'provider_credit_error': 'OpenRouter blocked the model request for billing or available credit (402). Check funding and in-flight spending before starting again.',
    'provider_permission_error': 'OpenRouter denied the model request (403). Ask the administrator to check model access, policies and budget restrictions.',
    'provider_request_rejected': 'OpenRouter rejected the request (400). Ask the administrator to check the model and token restrictions.',
    'provider_error': 'The provider rejected the request. Ask the administrator to check provider status and receipts.',
    'request_budget_exhausted': 'Check request limits, reservations and provider receipts before another run.',
    'transport_error': 'The provider timed out or could not be reached. Reconcile charges before retrying.',
    'malformed_model_output': 'The model returned an incomplete or invalid submission. Inspect its attempt history.',
    'semantic_error': 'Review was unavailable. The reviewer did not reach a usable decision on this submission.',
    'human_review_required': 'A reviewer raised an unresolved question. A person must inspect the source.',
}


def copy(text):
    # Support simple emphasis without enabling links, images or imported HTML.
    text = re.sub(r'(\*\*|__)(\S[^\n]*?)\1', r'<strong>\2</strong>', safe_text(text))
    text = re.sub(r'`([^`\n]+)`', r'<code>\1</code>', text)
    st.markdown(f'<div class="bodycopy">{text}</div>', unsafe_allow_html=True)


def status(record, mode='live'):
    if mode == 'mock':
        return OFFLINE_REVIEW
    if any(i['code'] == 'human_review_required' for i in record.get('issues', [])):
        return 'Requires human review'
    return {'passed': 'Accepted by reviewer', 'failed': 'Rejected by reviewer',
             'error': 'Evaluation unavailable'}.get(record.get('semantic_status'), 'Unevaluated')


def evaluation_summary(data):
    if data['mode'] == 'mock':
        return OFFLINE_REVIEW
    reviews = dict.fromkeys(status(record) for record in data['validations'].values())
    return '; '.join(reviews) or 'Evaluation not run'


def detail(role, data, pack):
    record = data.get('validations', {}).get(role, {})
    if record:
        st.caption(status(record, data['mode']))
    judge = role in JUDGES
    if not is_role_validated(data, role):
        state = data.get('agent_states', {}).get(role, 'Unavailable')
        if judge:
            if record.get('semantic_status') == 'error':
                state = 'REVIEW UNAVAILABLE'
            if data.get('execution_state') == 'FAILED' and state == 'SKIPPED':
                state = 'EXECUTION FAILED · SKIPPED'
            st.markdown(f'<div class="verdict-seal unavailable">{safe_text(state)} — NO VERDICT</div>',
                        unsafe_allow_html=True)
        else:
            st.warning('No accepted submission.')
        for issue in record.get('issues', []):
            copy(GUIDANCE.get(issue['code'], 'Inspect the validation findings in Evaluation and audit.'))
        return
    item = data['judges' if judge else 'advocates'][role]
    if judge:
        st.markdown(f'<div class="verdict-seal">VERDICT: {safe_text(item["verdict"])}</div>', unsafe_allow_html=True)
        st.markdown('**Main principle**')
        copy(item['main_principle'])
    else:
        st.markdown('**Position**')
        copy(item['position'])
    st.markdown('**Supporting reasons**' if judge else '**Three arguments**')
    for n, point in enumerate(item['reasons' if judge else 'arguments'], 1):
        copy(f"{n}. {point['text']}")
        with st.expander('Evidence · ' + ', '.join(point['evidence_ids'])):
            for eid in point['evidence_ids']:
                copy(eid + '  ' + pack.facts[eid])
    st.markdown('**Strongest objection**')
    copy(item['strongest_objection' if judge else 'strongest_opposition'])
    with st.expander('Response to the four advocates and objection' if judge else 'Response and concessions'):
        copy(item['response'])
    st.markdown('**What could change this judgment?**' if judge else '**Doubt**')
    copy(item['doubt'])
    if not judge:
        st.markdown(f"**Closing · {len(item['closing'].split())} / 120 words**")
        copy(item['closing'])
    audit = item['audit']
    if judge:
        with st.expander('Five framework questions'):
            for key, answer in audit['question_answers'].items():
                number = key.lstrip('Q')
                if number.isdecimal() and len(number) == 2 and int(number) in pack.requirements:
                    copy(f'Q{number}. {pack.requirements[int(number)].text}')
                copy(answer)
    with st.expander('Claims and alternatives'):
        for claim in audit['claims']:
            copy(f"{claim['kind'].replace('_', ' ').title()} · {', '.join(claim['evidence_ids'])}\n{claim['text']}")
        for row in audit['alternatives']:
            copy(row['name'] + ' · ' + ', '.join(row['evidence_ids']))
            for key in ('feasibility', 'time_available', 'control_of_forces', 'failure_consequences'):
                copy(f"{key.replace('_', ' ').capitalize()}: {row[key]}")


def arguments(data, pack):
    st.title('Arguments')
    st.write('Each advocate saw the same case and their own profile. Expand a submission to inspect its evidence.')
    for col, side, roles in zip(st.columns(2), ('Defense', 'Prosecution'), (ADVOCATES[:2], ADVOCATES[2:])):
        with col:
            st.subheader(side)
            for role in roles:
                with st.expander(pack.advocate_profiles[role].display_name, expanded=True):
                    detail(role, data, pack)


def judgments(data, pack):
    st.title('Independent judgments')
    st.write('These are interpretations inspired by three thinkers. Compare their reasons and doubts. The final assessment is yours.')
    with st.container(key='panel'):
        for n, (col, role) in enumerate(zip(st.columns(3), JUDGES)):
            with col, st.container(key='judge_' + role):
                st.markdown(f'<div class="kicker">Judge {chr(65+n)} · {role.title()}-inspired</div>', unsafe_allow_html=True)
                st.subheader(FRAMEWORKS[n])
                detail(role, data, pack)


def audit(data, pack):
    st.title('Evaluation and audit')
    meta = data['audit']
    st.write('See which submissions are available and whether an independent model reviewed them. A passing check does not guarantee the reasoning is sound.')
    rows = []
    for role in ROLES:
        rec = data.get('validations', {}).get(role, {})
        state = {'COMPLETED': 'Available', 'FAILED': 'Withheld', 'SKIPPED': 'Not started'}.get(
            data.get('agent_states', {}).get(role), 'Unavailable')
        rows.append((role.replace('_', ' ').title(), state, status(rec, data['mode']) if rec else '—'))
    st.markdown(render_judicial_table_html(('Participant', 'Submission', 'Model review'), rows), unsafe_allow_html=True)
    render_download_reports(result_for_display(data), pack)
    with st.expander('Advanced: run identity and model assignments'):
        copy(f"Case TRB-JS-001 · {data['run_id']} · {meta.get('version', 'Version unavailable')} · {data['mode']}")
        for role, model in meta.get('participant_models', {}).items():
            copy(f"{role.replace('_', ' ').title()} · {model}")
        copy('Reviewer · ' + str(meta.get('evaluator_model') or 'Disabled or unavailable'))
    with st.expander('Advanced: evidence checks and repair history'):
        st.write('Acceptance records the configured checks. Open each point to compare its claim with the source. '
                 'A valid reference establishes the identity of the fact. Its interpretation still needs review.')
        for role, rec in data['validations'].items():
            outcome = 'Format and evidence references accepted' if rec['valid'] else 'Withheld · see findings'
            copy(f"{role.replace('_',' ').title()} · {outcome} · {status(rec, data['mode'])}")
            history = meta.get('attempt_history', {}).get(role, [])
            if rec['attempts'] > 1 and not history:
                st.caption('Prior attempt details unavailable in this file.')
            for event in history:
                copy(f"Attempt {event['attempt']} · {event['review']} · " + ', '.join(event['issues']))
            for issue in rec['issues']:
                copy(f"{issue['code']} · {issue['path']}")
                copy(GUIDANCE.get(issue['code'], 'Review the cited field and original evidence before proceeding.'))
    with st.expander('Advanced: timing, tokens and provider charges'):
        copy(f"Elapsed seconds: {meta.get('elapsed_seconds') or 'Unavailable'}")
        usage = meta.get('usage')
        if not usage:
            st.write('Offline simulation: no provider calls.' if data['mode'] == 'mock' else 'Measurements unavailable.')
        else:
            if usage.get('cost_usd') is None:
                st.warning('Incomplete provider receipts. Reconcile billing before another start.')
            for field, label in [('requests','Requests'),('input_tokens','Input tokens'),('output_tokens','Output tokens'),
                                 ('reasoning_tokens','Reported reasoning tokens'),
                                 ('cost_usd','Provider-reported cost (USD)'), ('max_cost_usd','Local estimated ceiling (USD)'),
                                 ('reported_plus_reserved_usd','Reported plus reserved (USD)')]:
                copy(f"{label}: {usage[field] if usage.get(field) is not None else 'Unknown'}")
            for call in usage.get('calls', []):
                copy(f"{call.get('role')} · {'Review' if call.get('evaluator') else 'Generation'} · "
                     f"{call.get('elapsed_seconds', 'Unknown')} s · USD {call.get('cost_usd') if call.get('cost_usd') is not None else 'unknown'}")
