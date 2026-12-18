import asyncio
import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from openai import APIConnectionError, APITimeoutError, RateLimitError, InternalServerError, AuthenticationError, PermissionDeniedError

from .evidence import ADVOCATES, JUDGES, ROOT, accept_charge_sheet, digest, profile
from .errors import ModelOutputError, RequestBudgetExceeded
from .evaluator import evaluate
from .prompt_builder import build
from .schemas import Advocate, Judge, Issue, RunResult, Validation
from .validators import validate


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str) + '\n', encoding='utf-8')
    temp.replace(path)


async def run_tribunal(settings, provider=None, charge_sheet=None):
    if settings.mode not in ('mock', 'live') or not 0 <= settings.max_repairs <= 2 or settings.concurrency < 1 or (settings.mode == 'mock' and settings.semantic_review):
        raise ValueError('Invalid run settings')
    # Reject malformed, wrong-case or altered inputs before creating a provider
    # and before any call can be made.
    case = accept_charge_sheet(charge_sheet)
    for role in ADVOCATES + JUDGES:
        profile(role)
    if provider is None:
        if settings.mode == 'mock':
            from .mock import MockProvider
            provider = MockProvider()
        else:
            from .llm_client import OpenRouterProvider
            provider = OpenRouterProvider(settings)
    started = time.monotonic()
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:10]
    directory = Path(settings.runs_dir) / run_id
    directory.mkdir(parents=True, exist_ok=False)
    fact_ids = {f['evidence_id'] for f in case['facts']}
    evidence_hash = digest(case)
    save(directory / 'evidence_snapshot.json', case)
    audit = {'evidence_hash': evidence_hash, 'judge_input_hash': None, 'usage': None, 'model': settings.model if settings.mode == 'live' else 'offline-fixture', 'started_at': datetime.now(timezone.utc).isoformat(), 'elapsed_seconds': None, 'run_directory': str(directory), 'prompt_hashes': {}}
    agent_states = {role: 'PENDING' for role in ADVOCATES + JUDGES}
    execution_state = 'PENDING'
    def checkpoint():
        save(directory / 'manifest.json', {'run_id': run_id, 'mode': settings.mode, 'execution_state': execution_state, 'agent_states': agent_states, 'audit': audit})
    checkpoint()
    execution_state = 'RUNNING'
    checkpoint()
    semaphore = asyncio.Semaphore(settings.concurrency)

    async def run_role(role, arguments=None):
        agent_states[role] = 'RUNNING'
        checkpoint()
        model = Advocate if role in ADVOCATES else Judge
        messages = build(role, case, model.model_json_schema(), arguments)
        audit['prompt_hashes'][role] = digest(messages)
        previous = None
        issues = []
        semantic_status = 'not_run'
        attempts = 0
        for attempt in range(settings.max_repairs + 1):
            attempts += 1
            request = list(messages)
            if issues:
                if previous is not None:
                    request.append({'role': 'assistant', 'content': previous if isinstance(previous, str) else json.dumps(previous, ensure_ascii=False)})
                request.append({'role': 'user', 'content': (ROOT / 'prompts/repair.md').read_text(encoding='utf-8') + '\n' + json.dumps([x.model_dump() for x in issues], ensure_ascii=False)})
            try:
                async with semaphore:
                    try:
                        raw = await asyncio.wait_for(provider.generate(role, request, model.model_json_schema()), timeout=settings.timeout)
                    except (ModelOutputError, json.JSONDecodeError, ValueError) as exc:
                        previous = getattr(exc, 'raw_output', None)
                        issues = [Issue(code='malformed_model_output', message='Return a complete, valid JSON object matching the schema.', path='$')]
                        save(directory / 'attempts' / role / f'{attempt + 1}.validation.json', {'issues': [x.model_dump() for x in issues], 'semantic_status': semantic_status})
                        continue
                save(directory / 'attempts' / role / f'{attempt + 1}.json', {'response': raw, 'request_hash': digest(request)})
                output, issues = validate(role, raw, fact_ids)
                if output is not None and not issues and settings.semantic_review:
                    try:
                        async with semaphore:
                            issues = await asyncio.wait_for(evaluate(provider, role, case, profile(role), output.model_dump(mode='json'), arguments, settings.max_repairs), timeout=settings.timeout)
                        semantic_status = 'failed' if issues else 'passed'
                    except (AuthenticationError, PermissionDeniedError, RequestBudgetExceeded, APIConnectionError, APITimeoutError, RateLimitError, InternalServerError, TimeoutError):
                        semantic_status = 'error'
                        raise
                    except ModelOutputError:
                        semantic_status = 'error'
                        issues = [Issue(code='semantic_error', message='Semantic evaluator returned invalid output after bounded repairs.', path='$')]
                        save(directory / 'attempts' / role / f'{attempt + 1}.validation.json', {'issues': [x.model_dump() for x in issues], 'semantic_status': semantic_status})
                        break
                    except Exception:
                        semantic_status = 'error'
                        issues = [Issue(code='semantic_error', message='Semantic evaluator failed; no semantic approval was obtained', path='$')]
                save(directory / 'attempts' / role / f'{attempt + 1}.validation.json', {'issues': [x.model_dump() for x in issues], 'semantic_status': semantic_status})
                if not issues:
                    agent_states[role] = 'COMPLETED'
                    checkpoint()
                    return output, Validation(role_id=role, valid=True, issues=[], attempts=attempts, semantic_status=semantic_status)
                previous = raw
            except (AuthenticationError, PermissionDeniedError):
                issues = [Issue(code='authentication_error', message='Provider authentication or authorization failed.', path='$')]
                break
            except RequestBudgetExceeded:
                issues = [Issue(code='request_budget_exhausted', message='Global API request budget exhausted.', path='$')]
                break
            except (APIConnectionError, APITimeoutError, RateLimitError, InternalServerError, TimeoutError):
                issues = [Issue(code='transport_error', message='Provider transport failed or timed out.', path='$')]
                break
            except Exception:
                issues = [Issue(code='execution_error', message='Role execution failed unexpectedly.', path='$')]
                break
        agent_states[role] = 'FAILED'
        checkpoint()
        return None, Validation(role_id=role, valid=False, issues=issues, attempts=attempts, semantic_status=semantic_status)

    advocate_results = await asyncio.gather(*(run_role(role) for role in ADVOCATES))
    advocates = {role: result for role, (result, _) in zip(ADVOCATES, advocate_results) if result is not None}
    validations = {role: validation for role, (_, validation) in zip(ADVOCATES, advocate_results)}
    save(directory / 'advocate_checkpoint.json', {'evidence_hash': evidence_hash, 'advocates': {k: v.model_dump(mode='json') for k, v in advocates.items()}, 'validations': {k: v.model_dump(mode='json') for k, v in validations.items()}})
    judges = {}
    if len(advocates) == len(ADVOCATES):
        arguments = [advocates[role].model_dump(mode='json') for role in ADVOCATES]
        audit['judge_input_hash'] = digest({'case': case, 'arguments': arguments})
        results = await asyncio.gather(*(run_role(role, arguments) for role in JUDGES))
        judges = {role: result for role, (result, _) in zip(JUDGES, results) if result is not None}
        validations.update({role: validation for role, (_, validation) in zip(JUDGES, results)})
    else:
        for role in JUDGES:
            agent_states[role] = 'SKIPPED'
    status = 'completed' if len(judges) == 3 else 'incomplete'
    execution_state = 'COMPLETED' if len(judges) == 3 else ('PARTIAL_FAILURE' if judges else 'FAILED')
    error = None if status == 'completed' else ('An advocate failed validation; judges were not started.' if len(advocates) != 4 else 'One or more judges failed validation.')
    audit['elapsed_seconds'] = round(time.monotonic() - started, 3)
    result = RunResult(run_id=run_id, mode=settings.mode, status=status, advocates=advocates, judges=judges, validations=validations, error=error, audit=audit, execution_state=execution_state, agent_states=agent_states)
    save(directory / 'result.json', result.model_dump(mode='json'))
    checkpoint()
    for role, judgment in judges.items():
        (directory / f'{role}.md').write_text(f'# {role} — {"offline fixture" if settings.mode == "mock" else "independent judgment"}\n\nVerdict: {judgment.verdict}\n\nMain principle: {judgment.main_principle}\n\nReasons:\n' + '\n'.join(f'- {p.text} ({", ".join(p.evidence_ids)})' for p in judgment.reasons) + f'\n\nStrongest objection: {judgment.strongest_objection}\n\nResponse: {judgment.response}\n\nDoubt: {judgment.doubt}\n', encoding='utf-8')
    return result
