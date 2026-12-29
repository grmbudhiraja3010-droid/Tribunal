"""Expandable, task-oriented help for first-time reviewers."""
import streamlit as st


def how_to_use():
    with st.expander('How to use'):
        st.write('Tribunal examines whether Jon Snow’s decision was justified given what he could know at the time. '
                 'Four advocates argue separately and three judges weigh their arguments independently. '
                 'You make the final decision. Start with the case and a previous AI result.')
        with st.expander('Quick starts'):
            st.markdown("""
**A. View previous AI results**
1. On **The case**, click **View V1 Results — Single-model Tribunal**.
2. Read **Arguments**, compare **Judgments**, then open **Evaluation and audit** for reports.
3. On any results tab, click **View V1 Results** or **View V2 Results** to compare without leaving the tab or using credits.

**B. Generate a fresh AI result as the instructor**
1. On **The case**, choose the included sheet or submit the unchanged template, then select **Tribunal version**.
2. Select **Live execution** under **How to run**, review the spending limit, enter **Instructor access code**, check **I authorize this paid run**, and click **Run Tribunal** once.
3. Wait for the four advocates and then the three judges. Download **Run Snapshot (.json)** from **Evaluation and audit** before closing. Use **Start New Tribunal** to return to The case and authorize another run separately.

**C. Explore the offline demonstration**
1. On **The case**, use the included charge sheet and choose **Tribunal version**.
2. Select **Offline demonstration** if a mode choice is shown. Click **Explore offline demonstration**.
3. Explore **Arguments**, **Judgments** and **Evaluation and audit**. Outputs are fixed examples labeled **Not evaluated — offline demonstration**; no models are called.
""")
        with st.expander('The case · evidence, input and execution'):
            st.markdown("""
- Read **The decision** and the case summary. Expand **Agreed evidence · F11–F18** to see the facts and their limits; **Open questions and evidence rules** explains what remains disputed.
- Choose **Use the included charge sheet**, or choose **Upload a charge sheet**, click **Download charge sheet (.json)** and upload the unedited JSON (up to 64 KB). Whitespace or key order may differ, but the case ID, wording and ordered facts must match. New facts, altered fields and result files are rejected.
- **Tribunal version** sets the next run: V1 uses one model in seven separate roles; V2 uses seven different models. The case, instructions and judging sequence stay the same. Previous AI result buttons open their own recorded versions regardless of this selection.
- Previous results are already generated, and demonstrations use examples. Only a fresh **Live execution** consumes API credits and needs the separate instructor code. Enter it and confirm for each run. **Run Tribunal** checks authorization and provider allowance, then shows the stage and how many of seven roles have finished. Stay on the page while the run proceeds. Only a complete accepted advocacy panel reaches judging.
- **Displayed run** shows the active version, original date, source and evaluation. The setup controls only affect the next run. After inspecting history, **Return to Fresh Result** restores your latest completed or partial live panel in this session.
""")
        with st.expander('Arguments · four independent submissions'):
            st.markdown("""
- **Defense**: Jon Snow and Tyrion Lannister. **Prosecution**: Daenerys Targaryen and Grey Worm.
- Open each name to read the position, three points, strongest challenge, reply, doubt and closing. These are assigned perspectives. Expand **Evidence** under a point to compare it with the agreed fact; a reference alone does not prove the point.
- The reply addresses the opposing case; the doubt shows what could change the position. A withheld submission is unavailable and can block all judging. Open **Evaluation and audit** for the reason, or go to **Judgments** once arguments are available.
""")
        with st.expander('Judgments · three separate opinions'):
            st.markdown("""
- **Duty and Right** (Kant-inspired) asks about duties, rights and rules that can apply to everyone.
- **Harm and Liberty** (Mill-inspired) weighs foreseeable harms, alternatives and effects on freedom.
- **Power and Responsibility** (Arendt-inspired) examines collective authority, coercion and individual responsibility.
- Compare each verdict, principle and supporting reasons. Read the strongest objection, reply, reversal condition and assigned framework answers. A withheld judge has no verdict. The app never combines opinions or chooses a winner; your assessment stays yours.
""")
        with st.expander('Evaluation and audit · checks, costs and downloads'):
            st.markdown("""
- **Submission** shows whether an output was available, withheld or not started. **Model review** shows a separate evaluator’s outcome. Unevaluated or unavailable review is no approval; a human referral needs independent inspection.
- **Advanced: run identity and model assignments** shows the recorded version, participants and reviewer. **Advanced: evidence checks and repair history** shows structure checks (required fields and format), evidence checks (allowed fact references), and why a bounded repair or failure occurred. Semantic evaluation assesses support and reasoning but can miss errors.
- **Advanced: timing, tokens and provider charges** shows elapsed seconds, units of text processed, and actual provider charges when reported. Missing numbers are unknown. Viewing old results and using examples creates no new bill.
- Under **Download reports**, choose **Run Snapshot (.json)** for the whole result, **Full Dossier (.md)** for a readable copy, or **Judge A · Kant (.md)**, **Judge B · Mill (.md)** or **Judge C · Arendt (.md)** under **Independent Judge Rulings**. Download before leaving a hosted session. To reopen, expand **Review previous results**, upload the snapshot (up to 2 MB), and click **Inspect Uploaded Result**. The upload’s origin remains unverified.
""")
        with st.expander('Troubleshooting'):
            st.markdown("""
- **Disabled or rejected input:** use the included sheet or download and upload a fresh template. Wait for another execution to finish.
- **Previous result unavailable:** ask the administrator to check the deployment file and checksum. You can still use the offline demonstration or inspect an authorized upload.
- **Live execution unavailable:** open **Live setup diagnostics** on **The case**. An instructor-code rejection is separate from an OpenRouter error. If OpenRouter denies `/credits`, the administrator must verify the inference key has account-credit access. Ask them to check the key limit and account credits, and wait for the cooldown after a run.
- **Participant failed or judgment withheld:** check **Evaluation and audit**, preserve the available reports and check receipts before considering a new run. The app never substitutes a previous verdict or repeats a complete run automatically.
- **Host is waking:** wait for the service to load, then sign in again if needed. New hosted results may be lost when the session or service ends; reopen a saved snapshot using **Review previous results**.
""")
