import asyncio
import json
import time
import uuid
from contextlib import suppress
from datetime import datetime, timezone
from pathlib import Path
from jsonschema import Draft202012Validator
from openai import APIConnectionError, APITimeoutError, APIStatusError, RateLimitError, InternalServerError

from .evidence import ADVOCATES, JUDGES, ROOT, accept_charge_sheet, digest, profile
from .errors import ModelOutputError, RequestBudgetExceeded
from .evaluator import evaluate
from .prompt_builder import build, generation_schema
from .repair import reconstruct, repair_plan
from .schemas import Issue, RunResult, Validation
from .storage import StorageError, judgment_report, save, verify_artifacts, write_text
from .validators import validate


async def _phase(roles, run_role, arguments=None):
    """A failed checkpoint must not leave sibling tasks writing in the background."""
    tasks = []

    async def run_one(role):
        try:
            return await run_role(role, arguments)
        except StorageError:
            # Cancel immediately, before another ready task starts its own retries.
            for task in tasks:
                if task is not asyncio.current_task():
                    task.cancel()
            raise

    tasks.extend(asyncio.create_task(run_one(role)) for role in roles)
    try:
        return await asyncio.gather(*tasks)
    except BaseException:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        raise


async def run_tribunal(settings, provider=None, charge_sheet=None, *, progress=None):
    if settings.mode not in ('mock', 'live') or not 0 <= settings.max_repairs <= 2 or settings.concurrency < 1 or (settings.mode == 'mock' and settings.semantic_review):
        raise ValueError('Invalid run settings')
    # Reject malformed, wrong-case or altered inputs before creating a provider
    # and before any call can be made.
    case = accept_charge_sheet(charge_sheet)
    profiles = {role: profile(role) for role in ADVOCATES + JUDGES}
    owns_client = provider is None and settings.mode == 'live'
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
    try:
        directory.mkdir(parents=True, exist_ok=False)
        return await _execute(settings, provider, case, profiles, directory, started, progress)
    except StorageError as exc:
        exc.run_id = run_id
        raise
    except OSError as exc:
        error = StorageError(directory, exc)
        error.run_id = run_id
        raise error from exc
    finally:
        if owns_client:
            await provider.client.close()


async def _execute(settings, provider, case, profiles, directory, started, progress=None):
    run_id = directory.name
    fact_ids = {f['evidence_id'] for f in case['facts']}
    evidence_hash = digest(case)
    save(directory / 'evidence_snapshot.json', case)
    audit = {
        'evidence_hash': evidence_hash, 'judge_input_hash': None, 'usage': None,
        'version': settings.version, 'participant_models': settings.participant_models,
        'model': ('offline-fixture' if settings.mode == 'mock' else
                  settings.model if settings.version == 'v1' else 'per-participant'),
        'evaluator_model': settings.evaluator_model if settings.semantic_review else None,
        'started_at': datetime.now(timezone.utc).isoformat(), 'elapsed_seconds': None,
        'run_directory': str(directory), 'prompt_hashes': {}, 'attempt_history': {},
    }
    agent_states = {role: 'PENDING' for role in ADVOCATES + JUDGES}
    execution_state = 'PENDING'
    def checkpoint():
        save(directory / 'manifest.json', {'run_id': run_id, 'mode': settings.mode, 'execution_state': execution_state, 'agent_states': agent_states, 'audit': audit})
        if progress and execution_state == 'RUNNING':
            progress(dict(agent_states))
    checkpoint()
    execution_state = 'RUNNING'
    checkpoint()
    semaphore = asyncio.Semaphore(settings.concurrency)

    async def run_role(role, arguments=None):
        history = audit['attempt_history'][role] = []
        agent_states[role] = 'RUNNING'
        checkpoint()
        schema = generation_schema(role, profiles[role])
        messages = build(role, case, schema, arguments, role_profile=profiles[role])
        audit['prompt_hashes'][role] = digest(messages)
        previous = None
        reviewed = set()
        generated = set()
        malformed = set()
        scoped = getattr(provider, 'supports_field_repairs', False) is True
        issues = []
        attempts = 0
        for attempt in range(settings.max_repairs + 1):
            if issues:
                history.append({'attempt': attempt, 'review': semantic_status, 'issues': [x.code for x in issues]})
            semantic_status = 'not_run'
            attempts += 1
            request = list(messages)
            requested = schema
            if issues:
                if previous is not None:
                    request.append({'role': 'assistant', 'content': previous if isinstance(previous, str) else json.dumps(previous, ensure_ascii=False)})
                feedback = [x.model_dump() for x in issues]
                if scoped and isinstance(previous, dict) and Draft202012Validator(schema).is_valid(previous):
                    requested, feedback = repair_plan(role, previous, issues, schema, case)
                request.append({'role': 'user', 'content': (ROOT / 'prompts/repair.md').read_text(encoding='utf-8') + '\n' + json.dumps(feedback, ensure_ascii=False)})
            try:
                async with semaphore:
                    try:
                        raw = await asyncio.wait_for(provider.generate(role, request, requested), timeout=settings.timeout)
                        record = {'request_hash': digest(request)}
                        if requested is not schema:
                            if not Draft202012Validator(requested).is_valid(raw):
                                raise ModelOutputError(raw_output=json.dumps(raw))
                            paths = feedback['target_paths']
                            record.update(patch=raw, base_attempt=attempt, patch_format='nested', target_paths=paths)
                            try:
                                raw = reconstruct(previous, raw, paths)
                            except ValueError as exc:
                                raise ModelOutputError(raw_output=json.dumps(raw)) from exc
                            if not Draft202012Validator(schema).is_valid(raw):
                                raise ModelOutputError(raw_output=json.dumps(raw))
                    except (ModelOutputError, json.JSONDecodeError, ValueError) as exc:
                        previous = getattr(exc, 'raw_output', None)
                        if previous is not None:
                            save(directory / 'attempts' / role / f'{attempt + 1}.json',
                                 {'response': previous, 'request_hash': digest(request)})
                        issues = [Issue(code='malformed_model_output', message='Return a complete, valid JSON object matching the schema.', path='$')]
                        save(directory / 'attempts' / role / f'{attempt + 1}.validation.json', {'issues': [x.model_dump() for x in issues], 'semantic_status': semantic_status})
                        if requested is not schema:
                            # A rejected patch cannot serve as a complete base.
                            # Never broaden its scope to a new full generation.
                            break
                        if scoped and previous is not None:
                            key = digest(previous)
                            if key in malformed:
                                break
                            malformed.add(key)
                        continue
                save(directory / 'attempts' / role / f'{attempt + 1}.json', {**record, 'response': raw})
                output, issues = validate(role, raw, fact_ids, role_profile=profiles[role], generated=True)
                fingerprint = digest(output.model_dump(mode='json') if output is not None else raw)
                repeated = fingerprint in reviewed or (scoped and fingerprint in generated)
                generated.add(fingerprint)
                if repeated:
                    issues = [Issue(code='unchanged_repair', message='Previously rejected content repeated; review not repeated.', path='$')]
                if output is not None and not issues and settings.semantic_review:
                    reviewed.add(fingerprint)
                    try:
                        async with semaphore:
                            issues = await asyncio.wait_for(evaluate(provider, role, case, profiles[role], output.model_dump(mode='json'), arguments, settings.max_repairs), timeout=settings.timeout)
                        semantic_status = 'failed' if issues else 'passed'
                    except (APIStatusError, RequestBudgetExceeded, APIConnectionError, TimeoutError):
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
                if repeated or semantic_status == 'error' or any(issue.code == 'human_review_required' for issue in issues):
                    break
                if not issues:
                    agent_states[role] = 'COMPLETED'
                    checkpoint()
                    return output, Validation(role_id=role, valid=True, issues=[], attempts=attempts, semantic_status=semantic_status)
                previous = raw
            except StorageError:
                raise
            except RequestBudgetExceeded:
                issues = [Issue(code='request_budget_exhausted', message='Request limit, cost limit or billing hold. Check receipts before retrying.', path='$')]
                break
            except (APIConnectionError, APITimeoutError, RateLimitError, InternalServerError, TimeoutError):
                issues = [Issue(code='transport_error', message='Provider transport failed or timed out.', path='$')]
                break
            except APIStatusError as exc:
                code, message = {
                    400: ('provider_request_rejected', 'Provider rejected the request. Check model and token restrictions.'),
                    401: ('authentication_error', 'Provider rejected the API key during model execution (401).'),
                    402: ('provider_credit_error', 'Provider blocked the request for billing or available credit (402).'),
                    403: ('provider_permission_error', 'Provider denied the model request or applied a policy or budget restriction (403).'),
                }.get(exc.status_code, ('provider_error', 'Provider rejected the model request.'))
                issues = [Issue(code=code, message=message, path='$')]
                break
            except Exception:
                issues = [Issue(code='execution_error', message='Role execution failed unexpectedly.', path='$')]
                break
        agent_states[role] = 'FAILED'
        # Terminal provider failures may have no model response to persist.
        validation_path = directory / 'attempts' / role / f'{attempts}.validation.json'
        if not validation_path.exists():
            save(validation_path, {'issues': [x.model_dump() for x in issues], 'semantic_status': semantic_status})
        checkpoint()
        return None, Validation(role_id=role, valid=False, issues=issues, attempts=attempts, semantic_status=semantic_status)

    advocate_results = await _phase(ADVOCATES, run_role)
    advocates = {role: result for role, (result, _) in zip(ADVOCATES, advocate_results) if result is not None}
    validations = {role: validation for role, (_, validation) in zip(ADVOCATES, advocate_results)}
    save(directory / 'advocate_checkpoint.json', {'evidence_hash': evidence_hash, 'advocates': {k: v.model_dump(mode='json') for k, v in advocates.items()}, 'validations': {k: v.model_dump(mode='json') for k, v in validations.items()}})
    judges = {}
    if len(advocates) == len(ADVOCATES):
        arguments = [advocates[role].model_dump(mode='json') for role in ADVOCATES]
        audit['judge_input_hash'] = digest({'case': case, 'arguments': arguments})
        results = await _phase(JUDGES, run_role, arguments)
        judges = {role: result for role, (result, _) in zip(JUDGES, results) if result is not None}
        validations.update({role: validation for role, (_, validation) in zip(JUDGES, results)})
    else:
        for role in JUDGES:
            agent_states[role] = 'SKIPPED'
    status = 'completed' if len(judges) == 3 else 'incomplete'
    execution_state = 'COMPLETED' if len(judges) == 3 else ('PARTIAL_FAILURE' if judges else 'FAILED')
    error = None
    if status != 'completed':
        missing = 'One or more advocate submissions were withheld; judges were not started.' if len(advocates) != 4 else 'One or more judgments were withheld.'
        review_unavailable = [role.replace('_', ' ').title() for role, record in validations.items()
                              if record.semantic_status == 'error']
        error = missing
        if review_unavailable:
            error += ' Review unavailable for ' + ', '.join(review_unavailable) + '.'
    audit['elapsed_seconds'] = round(time.monotonic() - started, 3)
    if settings.mode == 'live' and hasattr(provider, 'usage_summary'):
        audit['usage'] = provider.usage_summary()
    result = RunResult(run_id=run_id, mode=settings.mode, status=status, advocates=advocates, judges=judges, validations=validations, error=error, audit=audit, execution_state=execution_state, agent_states=agent_states)
    # result.json is the publication point. A manifest alone is never a result.
    data = result.model_dump(mode='json')
    for role, judgment in judges.items():
        write_text(directory / f'{role}.md', judgment_report(settings.mode, role, judgment))
    checkpoint()
    try:
        verify_artifacts(directory, data)
        save(directory / 'result.json', data)
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        # Best effort only: interruption or a second lock can leave a terminal
        # manifest with no result. Readers always require the entire bundle.
        execution_state = 'FAILED'
        with suppress(StorageError):
            checkpoint()
        if isinstance(exc, StorageError):
            raise
        raise StorageError(directory / 'finalization', exc, 'verify') from exc
    return result
