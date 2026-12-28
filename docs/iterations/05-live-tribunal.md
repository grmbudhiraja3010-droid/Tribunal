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

**23 December 2026 · FAILED (incomplete).** Run `20261223T122127Z-67627c7e26`
started at 12:21:27 UTC. The populated plan matched the clean baseline
`a1202b50d84815e20522c20c05133aafeb0ec5b3`. One live execution was attempted.
No advocate passed both checks, so all judges were skipped. No verdicts
were produced. The run was not repeated.

### Preflight and controls

- The canonical charge sheet, F11–F18 in order with provenance, and Q19–24
  passed local checks. All seven extracts matched their complete assigned
  sections in the authorized pack after trimming outer whitespace. Checked
  each identity, the four admission markers and the three assigned question
  ranges before sending any case material. This extra check applied to this
  run only; the application's substring check remains a limitation.
- Used the project `.venv`, existing live orchestrator, configured models,
  production prompts, schemas, validators and semantic evaluator. A temporary
  local wrapper verified outbound inputs and recorded private responses,
  usage and costs. No application or model settings files changed.
- **Pre-run estimate:** at 14,000 input and 4,000 output tokens per call,
  seven generation/review pairs cost an estimated $0.4655; eleven pairs
  $0.7315. A review-heavy split (7 generations, 15 reviews) could reach
  $0.9215. These scenarios used prompt/completion price ceilings per million
  tokens of $0.25/$1.50 for generation and $1.50/$9 for review.
- The wrapper disabled provider fallback and checked reported costs plus
  reservations for outstanding and proposed requests against $0.75. Each
  reservation used request bytes plus 1,024 as a conservative input-token
  allowance and the full 4,000 output tokens. This was a local estimate,
  not a provider billing guarantee. Neither spending nor request limits
  stopped the run. Concurrency was three and the timeout was 90 seconds.

### Agent outcomes

All **8/8 advocate outputs** and **5/5 evaluator responses** passed local
validation against the JSON schemas sent to OpenRouter. The separate
application checks passed **3/4** initial and **2/4** repaired advocate
outputs. The evaluator rejected all five submissions it received. **0/4**
advocates passed on the first attempt; each used one content repair.

| Agent | First attempt | After repair | Final state |
|---|---|---|---|
| Jon Snow | Application checks passed; evaluator flagged three missing concessions and an unaudited alternative. | Extra `Must admit ` prefix broke the exact admission marker. No second review. | FAILED |
| Tyrion | Incomplete admission marker; no review. | Same truncated marker; no review. | FAILED |
| Daenerys | Application checks passed; evaluator flagged five missing visible admissions. | Application checks passed; evaluator rejected an unlabeled inference about the speech and immediacy of danger. | FAILED |
| Grey Worm | Application checks passed; evaluator flagged four missing visible admissions. | Application checks passed; evaluator found two proposed alternatives missing from the audit. | FAILED |
| Kant | Blocked by advocate failures. | No attempt, review or verdict; Q30–34 untested. | SKIPPED |
| Mill | Blocked by advocate failures. | No attempt, review or verdict; Q35–39 untested. | SKIPPED |
| Arendt | Blocked by advocate failures. | No attempt, review or verdict; Q40–44 untested. | SKIPPED |

**Isolation and gate verification.** Offline reconstruction matched all
eight generation request hashes, including each role's own prior candidate
and issues on repair. All five review hashes matched the correct case,
profile and individual submission. No peer submissions were sent. The
advocate checkpoint contained no accepted submissions, the judge input
hash was null and there were zero judge calls. Identical delivery of four
validated submissions to the judges and the production judge schema remain
untested. There are no judicial reasons to report.

### Admission, uncertainty and alternative checks

These are targeted offline checks of the saved candidates and evaluator
findings against the [rubric](../verification/SEMANTIC_RUBRIC.md). They do
not establish human acceptance or complete factual entailment.

- **Jon:** the repair addressed trust, procedure, Tyrion's influence,
  instability and weapon status in visible text. The weapon detail was
  not classified as a profile concession; F16 does not establish it.
  The repair added an alternative entry but still grouped coalition and
  military resistance. Feasibility and time received one word each.
- **Tyrion:** both markers stopped at 134 of 225 characters, omitting the
  uncertainty about prediction and what would otherwise have happened.
  The repair reduced the visible discussion of his advice, misjudgments
  and Varys to a general acknowledgment of failures. Exile lacked a
  separate analysis. No evaluator assessed either attempt.
- **Daenerys:** the repair brought post-surrender violence, civilian harm,
  further wars, fear and the danger of opposition into the argument. The
  second point still interpreted the threat without labeling the inference.
  The alternative's control field did not explain control of dragon and armies.
- **Grey Worm:** the repair addressed command responsibility, surrendered
  prisoners, grief and loyalty, and weakened institutions. The response
  mentioned diplomatic restraint and withdrawal of support without separate
  feasibility, timing, military-control and failure analyses.
- **R25–R29:** five of eight candidates included a `PREDICTION` claim.
  None used `COUNTERFACTUAL` despite hypothetical alternatives. Filled
  fields alone did not establish adequate analysis or consistent labeling.
  Substantive acceptance remains withheld.

**Diagnostic discrepancy:** Jon's second validation record retains
`semantic_status: failed` from his first attempt. The request and response
records show that only attempt one was reviewed. The orchestrator carries
the earlier status into a later structural failure. The original records
were preserved unchanged.

### Usage and storage

| Actual returned model | Requests | Input tokens | Output tokens | Total tokens | Reported cost (USD) |
|---|---:|---:|---:|---:|---:|
| `google/gemini-3.1-flash-lite` | 8 | 43,650 | 7,466 | 51,116 | $0.0221115 |
| `google/gemini-3.5-flash` | 5 | 18,793 | 13,089 | 31,882 | $0.1459905 |
| **Total** | **13/22** | **62,443** | **20,555** | **82,998** | **$0.168102** |

All 13 calls returned HTTP 200 and finished normally. Counts include four
initial generations, four content repairs and five reviews. There were no
transport retries or evaluator corrections. Output includes 12,205 reported
reasoning tokens. Wall time was **30.873 s**, including finalization;
the orchestrator recorded **30.530 s** before final persistence.
Costs sum the 13 returned `usage.cost` values. After Iterations 04 and 05,
the calculated remainder of the stated $5 budget is **$4.8300225**,
assuming no other spending. No account balance was queried.

Private local directory: `runs/iteration05-a1202b5/20261223T122127Z-67627c7e26/`.
`src.storage.load_stored_result` reopened and verified the failed bundle
from `result.json`, including the manifest, evidence, checkpoint and attempt
records. `attempts/` retains original and repaired submissions and validations;
`private_responses/` preserves the 13 response contents. `provider_usage.json`
and `control_summary.json` hold the additional measurements because the
application's `audit.usage` is empty. No private artifacts were published.
