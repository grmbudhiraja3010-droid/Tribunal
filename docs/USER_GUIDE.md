# Using Tribunal

Tribunal asks whether Jon Snow's decision was justified in light of what he could reasonably have known then. You make the final assessment. The three frameworks offer different ways to examine the same evidence. The application never chooses among them.

## Start on The case

1. Read the question and summary. Expand **How to use** for a walkthrough, **Agreed evidence · F11–F18** for the record and what it leaves open, and **Open questions and evidence rules** for what is disputed. An advocate's assertion alone cannot establish an event.
2. Select **Use the included charge sheet** or **Upload a charge sheet**. In upload mode click **Download charge sheet (.json)** and submit the unchanged file (64 KB maximum). An altered sheet, result file or invalid document blocks the run. Remove the file and use a fresh template to recover.
3. Choose **V1** for one model in seven separate roles or **V2** for seven different models. The same questions, profiles and checks apply. A selection stages the next execution; the displayed identity belongs to the active result.
4. **Explore offline demonstration** demonstrates the workflow with fixed examples for free. It cannot demonstrate model reasoning. **Live execution** sends private case data to external services and can incur charges even on failure. Use only with authorization. Review the limit, check **I authorize this paid run** and click **Run Tribunal**. Paid access may be disabled.
5. The progress bar reflects role transitions. The judges can begin only after all four advocates pass the configured checks. A new execution replaces the active result, including on failure. Do not refresh during a run: disconnecting may lose the active view while charges continue.

## Compare the submissions

- **Arguments:** Jon Snow and Tyrion Lannister present the defense. Daenerys Targaryen and Grey Worm present the prosecution. Expand each cited source. Check the position, three points, strongest challenge, reply and concessions, doubt, closing, claims and alternatives.
- **Judgments:** compare Duty and Right, Harm and Liberty, and Power and Responsibility. On narrow screens scroll through the same three opinions. Expand each reply, framework answers and alternatives. Ask which premises support the conclusion and which uncertainties could change it. An unavailable judge has no verdict.
- **Evaluation and audit:** check submission availability and review outcome. Expand the **Advanced** sections for identity, models, evidence checks, attempts, timing and receipts. Model review can accept, reject or refer a submission; it can also be unavailable, which does not mean the participant was rejected. Even accepted submissions can contain unsupported claims.

Download the dossier, separate Markdown briefs, JSON snapshot and validation CSV here. Keep files private; use a safe text viewer for imported reports. A missing report records the absence of an eligible submission. Export before leaving a hosted session.

## Failures and historical demonstrations

If a participant fails, inspect the remaining submissions and the findings. A failed advocate blocks judging; a failed judge leaves successful peers intact. For a timeout, authentication, billing or storage error, ask the administrator to check configuration, private records and charges first. There is no automatic continuation. Starting again creates a separate execution. Never re-run to recover a file.

For a previous result, expand **Review previous results**. On a private local installation, choose a run and click **Load Selected Run**. For hosted review, ask the owner for the authorized V1 and V2 **Run Snapshot (.json)** files. Upload one (2 MB maximum), click **Inspect Uploaded Result**, then open **Arguments**, **Judgments** and **Evaluation and audit**. Repeat with the other file; the app shows one active result at a time. Uploads are historical, unverified files and make no model calls. For version and date, use **Displayed run**; the version selector controls the next execution. Keep snapshots private. See [setup](../README.md#installation-and-configuration) and [deployment](DEPLOYMENT.md).
