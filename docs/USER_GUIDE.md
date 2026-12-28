# Using Tribunal

Tribunal asks whether Jon Snow's decision was justified in light of what he could reasonably have known then. You make the final assessment. The three frameworks offer different ways to examine the same evidence. The application never chooses among them.

## Start on The case

1. Read the question and summary. Expand **Agreed evidence** for F11–F18 and **Open questions and evidence rules** for what is disputed. An advocate's assertion alone cannot establish an event.
2. Use the bundled sheet, or download the **Charge-sheet template** and select **Upload Charge-Sheet JSON**. Submit the unchanged JSON (64 KB maximum). An altered sheet, result file or invalid document blocks the run. Remove the file and use a fresh template to recover.
3. Choose **V1** for one model in seven separate roles or **V2** for seven different models. The same questions, profiles and checks apply. A selection stages the next execution; the displayed identity belongs to the active result.
4. **Backend Mock (Offline)** demonstrates the workflow with fixed examples for free. It cannot demonstrate model reasoning. **Backend Live (OpenRouter)** sends private case data to external services and can incur charges even on failure. Use only with authorization. Review the limit, reviewer setting and confirmation. Paid access may be disabled.
5. Press **Run Tribunal** once. The progress bar reflects recorded role transitions. The three judges can begin only after all four advocates pass the configured checks. A new execution replaces the active result, including on failure. Do not refresh during a run: disconnecting may lose the active view while charges continue.

## Compare the submissions

- **Arguments:** Jon Snow and Tyrion Lannister present the defense. Daenerys Targaryen and Grey Worm present the prosecution. Expand each cited source. Check the position, three points, strongest challenge, reply and concessions, doubt, closing, claims and alternatives.
- **Judgments:** compare Duty and Right, Harm and Liberty, and Power and Responsibility. On narrow screens scroll through the same three opinions. Expand each reply, framework answers and alternatives. Ask which premises support the conclusion and which uncertainties could change it. An unavailable judge has no verdict.
- **Evaluation and audit:** check the run identity, models, states, attempts, timing and receipts. Format and reference checks cover structure and citation IDs. Model review can accept or reject a submission, refer it for human review, remain unevaluated or be unavailable. A referral withholds the submission pending human inspection. Even accepted submissions can contain unsupported claims.

Download the dossier, separate Markdown briefs, JSON snapshot and validation CSV here. Keep files private; use a safe text viewer for imported reports. A missing report records the absence of an eligible submission. Export before leaving a hosted session.

## Failures and historical demonstrations

If a participant fails, inspect the remaining submissions and the findings. A failed advocate blocks judging; a failed judge leaves successful peers intact. For a timeout, authentication, billing or storage error, ask the administrator to check configuration, private records and charges first. There is no automatic continuation. Starting again creates a separate execution. Never re-run to recover a file.

For a previous result, expand **Inspect a previous result**. Select a finalized local run and click **Load Selected Run**, or upload a result JSON (2 MB maximum) and click **Inspect Uploaded Result**. This makes no model calls. Confirm the ID and describe the material as a historical, unverified file. The example schema illustrates structure only. If access or materials are missing, contact the course administrator. See [local setup](../README.md) and [deployment](DEPLOYMENT.md).
