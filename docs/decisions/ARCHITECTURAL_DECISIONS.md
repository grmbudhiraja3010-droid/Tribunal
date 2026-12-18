# Architectural decision records

Each rationale below is **retrospective**: it explains the current design using the original user request and existing code. Alternatives are engineering comparisons, not claims that an earlier team formally evaluated them. No historical approvals are inferred.

## ADR-01: Python and asyncio
- Decision: use Python `asyncio` for independent network-bound role calls and a barrier between advocates and judges.
- Alternatives: serial execution; threads; a graph orchestration framework.
- Reason and consequences: Python fits Pydantic and the specified SDK; asyncio permits parallel waiting while preserving explicit control. Blocking file operations remain synchronous and concurrency does not guarantee independent model reasoning.

## ADR-02: OpenRouter
- Decision: use OpenRouter's OpenAI-compatible API, with model IDs in environment configuration.
- Alternatives: a direct single-provider SDK; local models.
- Reason and consequences: user specified OpenRouter and configurable models; the adapter avoids binding roles to one provider's model. Structured-output support and availability vary by model. No live compatibility is established by offline tests.

## ADR-03: isolated advocate contexts
- Decision: issue stateless, role-specific requests using a shared immutable factual snapshot.
- Alternatives: shared chat history; sequential advocate debate.
- Reason and consequences: prevents another advocate's submission influencing generation, permits concurrent execution and simplifies payload testing. Shared model weights can still introduce correlated bias.

## ADR-04: no judge communication
- Decision: each judge receives identical case and four validated arguments, its own profile, and no peer judgment.
- Alternatives: sequential judging; deliberation; shared memory.
- Reason and consequences: the original pack and Session 4 require independent reports. Request isolation is testable; intellectual independence and model quality cannot be proven from request separation alone.

## ADR-05: no aggregate verdict
- Decision: retain three individual verdicts and reasons, leaving any final judgment to the human.
- Alternatives: majority vote, consensus agent, averaged score.
- Reason and consequences: judges measure different moral questions and the course expressly prohibits merging. A frontend must present all three accessibly without a winner indicator.

## ADR-06: structured schemas
- Decision: use strict Pydantic role models and generated JSON Schemas plus explicit cross-field rules.
- Alternatives: free text; regex-only parsing; manually maintained unrelated schemas.
- Reason and consequences: stable fields allow mechanical checks and frontend integration. Schema validity cannot establish factual support or philosophical quality. `src/contract_schemas.py` generates public contract shapes from models and adds JSON Schema constraints.

## ADR-07: deterministic and semantic validation
- Decision: apply deterministic schema, citation, role and targeted safety checks; optionally run an isolated semantic evaluator; retain a human-review step.
- Alternatives: trust generated text; rely solely on a model reviewer; reject all model-generated inferences.
- Reason and consequences: deterministic checks are reproducible for exact properties, while semantic review can flag unsupported paraphrases and omissions. Both have false positives/negatives; no automatic layer guarantees truth.

## ADR-08: bounded repair
- Decision: allow at most two content corrections after an initial role output.
- Alternatives: no repair; unbounded retries; regenerate the entire tribunal.
- Reason and consequences: targeted repairs can fix local defects while bounding time and cost. Invalid outputs can still exhaust the budget. As of the 2026-12-19 iteration, malformed model JSON triggers bounded content repair; authentication, exhausted transport retries and request-budget failures terminate the affected role. Evaluator output has its own bounded repair loop under the shared request budget.

## ADR-09: evidence restrictions
- Decision: default to the original agreed factual record and require exact case input; treat unverified role concessions separately.
- Alternatives: open-web retrieval; accept profile claims as facts; unrestricted user-provided cases.
- Reason and consequences: preserves the course's factual and temporal boundary and avoids silently authorizing altered facts. It supports only one case and does not currently admit independently verified TV evidence.

## ADR-10: persistence and deployment
- Decision: persist local run snapshots, manifests and attempt records in ignored run directories; describe deployment/publication as future work requiring user authorization.
- Alternatives: no persistence; database; immediate hosted deployment.
- Reason and consequences: local files are simple to inspect and work offline. They do not provide multi-user durability, automatic resume, hosted access, database backup or a public repository. Session 4's deployed/public criterion remains open until verified.
