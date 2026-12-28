# Reviewer calibration · TRB-JS-001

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
