# Iteration 05 — First live Tribunal execution

## Intent
Execute the complete seven-agent Tribunal using real LLMs
and evaluate factual grounding and reasoning quality.

## Configuration
- Generation: Gemini 3.1 Flash Lite
- Evaluation: Gemini 3.5 Flash
- Four independent advocates
- Three independent judges
- Semantic evaluation enabled

## Execution controls
- One complete live execution only.
- Target expenditure below $0.75.
- Maximum 22 provider requests including retries.
- Maximum one content repair per role.
- No automatic subsequent runs.
- No credential exposure.
- No Git operations by the agent.

## Acceptance criteria
- Four validated advocate submissions.
- Three independent judgments.
- No combined verdict.
- Evidence and semantic validation recorded.
- Usage, latency and expenditure documented.
- Failures preserved and reported honestly.

## Verification
Pending live execution.