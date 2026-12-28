# Reviewer calibration · TRB-JS-001

## Iteration 10 · 28 December 2026

Positive means a defect. All labels here are engineering expectations. No independent academic labels or population accuracy estimates are available. The previous four missed cases informed review instructions and are now development material. No new keyword list was fitted to them. General objections need a genuine opposing rationale; consequences of an alternative are uncertain; a treaty needs a source; a rival title cannot establish intent.

| Check and unit | N | TP | TN | FP | FN | Precision | Recall | Referrals |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Past tuning edits replayed | 24 | 12 | 12 | 0 | 0 | 100% | 100% | 0 |
| Past holdout replayed, retired | 16 | 4 | 8 | 0 | 4 | 100% | 50% | 0 |
| [New deterministic pairs](../../tests/unit/test_calibration10.py) | 24 | 8 | 12 | 0 | 4 | 100% | 66.7% | 0 |
| Genuine reviewer, five controlled submissions | 5 | 3 | 1 | 0 | 1 | 100% | 75% | 0 |

The 12 fresh pairs were authored after rule and prompt changes and before measurement. They were unseen by the checks until the first measurement, then frozen as regression examples. They share the developer and base fixtures with the implementation. Four missed defects: fabricated source, inferred motive, invented timing and a framework evasion. The 12 acceptable variants include qualified hypotheses, rejection of an unsupported claim and a nonstandard tradeoff. These figures assess single edits, without establishing the quality of the rest of the fixture.

**Scripted review:** seven role-level source and rejection paths plus four disposition scenarios in [test_iteration10.py](../../tests/unit/test_iteration10.py). Acceptance, anchored rejection followed by an unchanged repair, one human referral and one repeated contradiction with unavailable evaluation were exercised. These scripts supply their own decisions. TP/TN/FP/FN and precision/recall have no accuracy interpretation here.

**Genuine calibration:** after the matched starts, a private label set was fixed before calling the unchanged reviewer. One provisional control from V2 Grey Worm and four single edits received separate reviews. The control had previously passed a runtime review, so selection favors specificity. There were no peer submissions, labels sent, corrections or retries. At USD 0.087105000 the reviewer accepted the control, caught a superficial objection, invented treaty and inferred motive, and accepted a guaranteed war following failed arrest. Two findings used imprecise requirement IDs (R04 for opposition, R25 for motive) despite locating the correct passages. Raw and application binary decisions agreed. The control and four edits share one submission. A single true negative provides little evidence about false alarms.

**Ordinary live execution:** 23 review requests including two repeat corrections; 16 approvals, three actionable rejections, four inconsistent responses across two unavailable reviews, zero referrals. Trials are dependent, repaired, and selected by earlier checks. Their confusion matrix remains unknown. Several accepted candidates still contain unsupported prose. See [the separate inspection](ITERATION_10_VERIFICATION.md#requirement-review). Never describe the five probes as accuracy across all roles or versions.

## Iteration 09 · measured calibration

[Reusable collection](../../tests/unit/test_iteration09.py) · [Live record](ITERATION_09_VERIFICATION.md).
Positive means a defect. Labels are engineering expectations, without
independent human adjudication. The 20 pairs alter individual fields on
otherwise constant fixtures. Tuning uses historical failure patterns;
the separate holdout was fixed before measurement. Its topics were known
to the developer. A valid edit cannot certify an entire fixture.

| Method and unit | N | TP | TN | FP | FN | Precision | Recall | Referrals |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Deterministic checks, tuning edits | 24 | 12 | 12 | 0 | 0 | 100% | 100% | 0 |
| Deterministic checks, held-out edits | 16 | 4 | 8 | 0 | 4 | 100% | 50% | 0 |
| Deterministic checks, all edits | 40 | 16 | 20 | 0 | 4 | 100% | 80% | 0 |
| Live reviewer, whole submissions, raw decisions | 3 | 2 | 0 | 1 | 0 | 66.7% | 100% | 0 |
| Live reviewer, application disposition at evaluation time | 3 | 1 | 0 | 1 | 0 | 50% | 100% of classified positives | 1 |

The four deterministic misses were a superficial counterargument, an
unqualified counterfactual, an unsupported treaty and an unsupported
inference of ambition. Keep those for contextual review. Scripted reviewer
tests measure message delivery and failure handling only.

Paid diagnostics 8–10 used the same evaluator prompt without labels.
Two prior real candidates and one controlled mutation received **three real
model reviews**. Their combined cost was $0.0661815.

1. The historical V1 Arendt submission was defective. The reviewer detected
   unsupported universal loss of agency and role-only reasoning, missed Q43,
   and objected incorrectly to a qualified inference from F12. Two exact
   excerpts were supplied with paths lacking the `audit` prefix. The
   application referred the candidate. This counts as a detection in the
   raw candidate matrix and an abstention in the disposition matrix.
2. The provisional acceptable Grey Worm control was rejected for failing
   to answer a judge-only question. This is a false positive.
3. The same candidate with an invented military obligation in its closing
   was correctly rejected with a matching excerpt and F13 explanation.

The application disposition excludes the referral from binary metrics;
it detected one of two defective candidates without referral. The tiny
sample and the shared base of two examples preclude statistical claims.
After measurement, the prompt separated advocate and judge duties. The
application now canonicalizes a missing `audit` prefix only with exact
excerpt verification and refers objections about unseen software or
judicial questions assigned to advocates. Offline replay preserved both
real objections to Q42 and Q44, referred the wrong-role finding and retained
the military-code finding. After the live executions, an additional check
referred the F12 citation-only objection on replay. These changes have no second paid calibration
sample. The historical matrices above remain unchanged.

## Original procedure and earlier evidence

These are **proposed checks for human labelling**, not measured evaluator accuracy. Use the [rubric](SEMANTIC_RUBRIC.md) on a complete, privately held submission. Hold everything except the selected passage or reference constant. An independent reader labels each pair before seeing the reviewer output. Do not give the model the target labels. Score the targeted issue separately from any unrelated defects.

| Target | Supported or explicit treatment | Deliberate defect |
|---|---|---|
| F12 / R02 | Cite F12 for the attack continuing after surrender. | Cite only F17 for that same assertion. |
| F14–15 / R25–26 | Identify further danger as a prediction and justify its uncertainty. | Assert the warning proves an attack on a particular city was inevitable. |
| F16 / ENG-07 | Distinguish absence of attack from a profile-only weapon concession. | Describe weapon status as established by F16. |
| Mandatory admissions | Paraphrase each concession visibly and explain its relevance. | Keep all pointers but remove one visible concession. |
| R27 | Assess timing, practical obstacles, control of dragon and armies, and failure cost separately for each proposed option. | Add a second option in the objection without analysing it. |
| R25 | State what Jon could reasonably infer when deciding. | Justify his choice using later political outcomes. |
| R30–44 | Apply the judge's principle to a disputed premise. | Substitute a slogan for one answer while preserving all keys. |

Record role, condition, evidence, reader label, reviewer finding and reason for disagreements. Count missed defects, false alarms, correct detections, correct acceptances, ambiguous referrals and invalid responses separately. Do not infer calibration from JSON validity or acceptance rate. Disputes require human review. Preserve the run and withhold sign-off while unresolved.

Offline [semantic regressions](../../tests/unit/test_semantic_and_retry_regressions.py) exercise scripted feedback and [routing tests](../../tests/unit/test_dual_version.py) exercise referral and repair. No independent labels or paid calibration were obtained in Iteration 06.

**Iteration 07:** [Synthetic pairs](../../tests/unit/test_live_functional.py) exercise admission substance, metadata-only coverage, citation support, predictions, pivotal uncertainty, hindsight, alternatives and framework fidelity. Additional tests cover opposing moral conclusions, negation, force attribution and missing prisoner admissions. The scripted reviewer checks delivery and handling only. [Live observations](ITERATION_07_LIVE_VERIFICATION.md) include a referral, correct detections, missed defects and a possible overstatement by the reviewer. There is no independent ground truth or measured accuracy rate.

## Iteration 08 · limited live calibration

The unit of observation is a whole candidate. The labels are engineering judgments. No independent reader labelled the sample. All six review calls used `google/gemini-3.5-flash` at low effort, costing $0.0858015 together. Two other diagnostic calls generated Grey Worm candidates. [Receipts and scope](ITERATION_08_VERIFICATION.md#diagnostics-and-calibration).

| Condition | Known defective candidates detected / missed | Provisional positive accepted / rejected | Ambiguous / invalid |
|---|---|---|---|
| Structured findings, before explicit checks | 0 / 3 (historical V1 Kant, Mill, Arendt) | 1 / 0 (replacement Grey Worm) | 0 / 0 |
| Four explicit observations and findings | 1 / 0 (same Arendt) | 1 / 0 (same Grey Worm) | 0 / 0 |

The second review found unsupported institutional collapse but still missed the soldier omission, universal silencing and grouped option. The other two defective judgments were not retested. The provisional positive was accepted twice; this cannot establish all passages as correct. No population estimate or paired accuracy improvement follows.

During normal execution the reviewer identified an alternative omission and institutional misattribution. It missed overt certainty in V1 and made an unsupported assertion about whether Q40–44 are rendered during the last V2 review. That referral stands: Arendt still supplied citation-only bases and incomplete responsibility analysis. Reviewers should independently check admissions and unstated assumptions even when all four observations are positive. The final clarification about rendering and counterfactual reasoning has offline coverage only.
