# Using Tribunal

Tribunal asks whether Jon Snow’s decision was justified given what he could reasonably have known at the time. Four advocates argue from the same agreed facts and three judges offer reasoned, independent opinions. You make the final assessment. The hosted app opens directly for public review without a sign-in code. Open **How to use** for help without leaving the app.

## A. View previous AI results

1. On **The case**, read **The decision**. Under **View Previous AI Results**, click **View V1 Results — Single-model Tribunal**.
2. Check the original date and version under **Displayed run**. Open **Arguments**, then **Judgments**, then **Evaluation and audit** for checks and downloads.
3. Click **View V1 Results** or **View V2 Results** from any results tab; you stay on that tab. Both are genuine owner-prepared runs, checked against the configured checksums. Viewing needs no credits or instructor code. **Return to Fresh Result** restores your latest completed or partial live panel in this session.

## B. Generate a fresh AI result

1. On **The case**, choose the included sheet or submit the unchanged template. Under **Tribunal version**, choose **V1 · One shared model** or **V2 · Seven distinct models**. The case, roles, checks and judging sequence are identical; only the seven participant assignments differ.
2. Choose **Live execution** under **How to run**. Review the displayed local USD limit, check **I authorize this paid run**, and click **Run Tribunal** once. A live run can incur charges even if it fails.
3. The app checks provider allowance and reports progress as advocate and judge roles finish. Keep the page open. Download **Run Snapshot (.json)** under **Evaluation and audit** before closing. For the other version, use **Start New Tribunal** to return to **The case** and authorize separately after the cooldown.

## C. Explore the offline demonstration

1. On **The case**, choose **Use the included charge sheet** and select **Tribunal version**.
2. Select **Offline demonstration** if **How to run** is visible. Click **Explore offline demonstration**.
3. Follow **Arguments**, **Judgments** and **Evaluation and audit**. Fixed example outputs show **Not evaluated — offline demonstration**. This workflow is free and does not measure live model behavior.

## The case

Expand **Agreed evidence · F11–F18** for the facts and what they do not establish, and **Open questions and evidence rules** for what is disputed. These are the only active factual sources. To submit input yourself, choose **Upload a charge sheet**, click **Download charge sheet (.json)** and upload the unedited file (up to 64 KB). Differences in JSON formatting or key order are fine; the case, wording, fields and ordered facts must match. A result snapshot is a different document and belongs under **Review previous results**.

Only **The case** has execution controls. **Tribunal version** changes the next run. **Displayed run** identifies the active result’s version, source, date and evaluation. Selecting a previous result, opening an upload or starting a new run changes the active view. **Current execution summary** shows the available roles.

## Arguments

- **Defense**: Jon Snow and Tyrion Lannister. **Prosecution**: Daenerys Targaryen and Grey Worm. Open each name to see the advocate’s position and three points.
- Expand **Evidence** beside a point to compare it with the agreed fact. Read the strongest challenge, the reply and admissions, the doubt and the closing. A doubt identifies a premise that could change the argument.
- A withheld submission did not pass the required checks. The judges start only after four accepted arguments. Open **Evaluation and audit** to see what happened, or proceed to **Judgments**.

## Judgments

- **Duty and Right** (Kant-inspired) considers duties, rights and rules that can be applied consistently.
- **Harm and Liberty** (Mill-inspired) weighs potential harm, alternatives and long-term freedom.
- **Power and Responsibility** (Arendt-inspired) distinguishes collective authority from coercion and asks who is responsible.

Compare each verdict and its principle, supporting reasons and evidence. Read the strongest objection, reply, assigned framework answers and the uncertainty that could reverse the ruling. A failed or withheld judge has no verdict. The other eligible judges remain visible. Their opinions are never averaged or combined. You decide what is persuasive.

## Evaluation and audit

The active result identifies the execution state. The table shows available, withheld or unstarted submissions and the reviewer’s outcome. Under **Advanced: run identity and model assignments**, see the execution ID, version, participants and reviewer. **Advanced: evidence checks and repair history** shows format checks (required fields and shape), evidence checks (allowed references), and bounded attempts to fix defects. Model review checks meaning and support; even a pass can miss unsupported reasoning. **Unevaluated** or **Evaluation unavailable** is no approval. A referral requires human attention.

Under **Advanced: timing, tokens and provider charges**, elapsed seconds measure the execution, tokens measure text processed, and the provider charge is shown when known. Historic measurements describe the original run. Viewing or opening a result incurs no new cost. Check the failure notice and receipts before attempting another live run.

Under **Download reports**, use **Full Dossier (.md)** for the overall report, **Run Snapshot (.json)** for the full result, and **Validation Log (.csv)** for the check summary. Under **Independent Judge Rulings**, use **Judge A · Kant (.md)**, **Judge B · Mill (.md)** or **Judge C · Arendt (.md)**. A missing opinion export records the absence of a ruling. Keep authorized downloads private. New hosted results are session-specific and temporary; download before closing.

To reopen, expand **Review previous results**, upload the authorized snapshot (up to 2 MB) and choose **Inspect Uploaded Result**. A local installation may also offer **Load Selected Run** for a local bundle. Uploaded files remain **Unverified Result File** even if they were originally downloaded from the deployment.

## Troubleshooting

| Problem | What to do |
|---|---|
| Run button disabled or charge sheet rejected | Use the included sheet or download and upload the unchanged template. Wait if a run is already in progress. |
| Previous AI panel unavailable | Ask the administrator to check the snapshot and checksum. Use a separately authorized upload or the offline demonstration meanwhile. |
| Instructor authentication fails | Use the distinct instructor code, check authorization again and submit once. If the mode is unavailable, ask the administrator. |
| Live execution is unavailable | Open **Live setup diagnostics** on **The case** for a configuration hint. A provider `401` indicates a rejected key. A reported `403 /credits` means the preflight did not recognize a balance-visibility denial it could safely continue past. A model-request `403` can indicate permission, policy or budget restrictions. Ask the administrator to check the [deployment instructions](DEPLOYMENT.md#protected-instructor-live-access). |
| Participant fails or judgment is withheld | Check **Evaluation and audit**, save the eligible reports, and reconcile any charges before authorizing another run. No replacement verdict or automatic repeat is offered. |
| Spending cannot be verified, credits are insufficient or cooldown is active | Ask the administrator to check the provider key limit and account funding. A restricted key can have enough allowance while the account cannot fund a model request. Wait for the cooldown and reconcile charges before a new confirmed run. Historical inspection and offline demonstrations remain available. |
| Cold start | Allow roughly a minute for the Render service to wake, then enter the course code if prompted. Open previous results again or reopen a downloaded snapshot. |
