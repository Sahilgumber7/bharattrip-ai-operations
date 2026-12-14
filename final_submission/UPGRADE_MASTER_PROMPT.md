# Upgrade master prompt

The text below is the user’s master instruction in this Codex session on 14 December 2026, copied for the prompt-history deliverable. The subsequent “do not mail” clarification is recorded separately in `PROMPT_HISTORY.md`.

---

You are upgrading my existing TravClan AI Operations Associate take-home submission. Work autonomously and finish the complete deliverable package. Do not stop after analysis or give me instructions—inspect, implement, test and produce the final files.

DEADLINE
Everything must be ready before 3:00 PM IST tomorrow, 15 December 2026.

EXISTING SUBMISSION
GitHub repository:
https://github.com/Sahilgumber7/bharattrip-ai-operations

The original submission included:
- BharatTrip_AI_Operations_WriteUp.pdf
- BharatTrip_AI_Operations_Submission.zip
- PROMPT_HISTORY.md
- Reconciliation engine
- Rule-based omnichannel intake agent
- Streamlit dashboard
- Standalone HTML dashboard
- Original Excel dataset

If the repository is not already present, clone it. Inspect every existing file before changing anything. Preserve useful existing functionality, but substantially improve the submission.

ASSESSMENT INPUTS
The Excel workbook contains:
- Read_Me
- Support_Tracker: approximately 755 data rows
- Finance_Tracker: approximately 689 data rows
- Escalations: approximately 155 data rows

The task is to diagnose why refund escalations increased despite stable refund volume and design a no-new-headcount solution.

The official deliverables are:
1. Maximum three-page PDF covering problem definition, analysis, solution and measurement.
2. A working AI prototype with one-line run/view instructions.
3. Actual prompt history showing how AI was used.

CORE REQUIREMENT
This must not merely be a prettier dashboard. Turn it into a credible, explainable Refund Operations Control Tower that helps Support and Finance determine:

- Which refund cases need attention?
- Why was each case flagged?
- Where did the operational lifecycle break?
- What should happen next?
- What can safely be communicated to the travel agent?

PHASE 1 — AUDIT THE ORIGINAL WORK

Before implementing improvements:

1. Inspect the workbook, existing source code, original write-up and prompt history.
2. Recalculate every number in the original submission directly from raw data.
3. Build reproducible analysis scripts so every reported metric can be traced to code.
4. Identify any unsupported or overly confident claims.
5. Clearly separate:
   - directly observed facts;
   - calculated findings;
   - reasonable hypotheses;
   - operational assumptions;
   - recommendations.
6. Never fabricate evidence, company policies, thresholds, causality or AI capabilities.
7. If a previous claim cannot be reproduced exactly, correct it everywhere.

Pay particular attention to validating:
- Monthly refund volume.
- Monthly escalation counts and escalation rate.
- Support-only records.
- Finance-only records.
- Matched records.
- Duplicate and malformed identifiers.
- Contradictory statuses.
- Support records marked closed without completed Finance payouts.
- Pending payout ageing.
- Amount differences and whether deductions explain them.
- Request-to-Finance handoff time.
- End-to-end payout time.
- Open escalation ageing.
- RF-1098 and RF-1099.
- Any claim involving an individual approver.
- The previous proposed ₹25,000 auto-approval threshold.

Do not present correlation as confirmed causation. For example, if approval activity stops after a certain date, describe it as an observed pattern requiring validation—not proof that a particular employee caused the bottleneck.

PHASE 2 — BUILD THE UPGRADED PROTOTYPE

Build a polished, reliable, locally runnable operations application. Prefer Streamlit if the existing app already uses it, unless the repository architecture strongly supports another approach.

The prototype should contain:

A. Executive Overview
- Total canonical refund cases.
- Current payout backlog.
- Support-only and Finance-only cases.
- Contradictory closed/pending cases.
- Open escalations.
- Ageing buckets.
- Escalation rate trend by month.
- Refund intake versus completed payout trend.
- Clear distinction between data snapshot metrics and operational targets.

B. Reconciliation Workbench
- Normalize ticket IDs, whitespace, casing, dates, agent names, routes and statuses.
- Match Support, Finance and Escalation records.
- Preserve original raw values for auditability.
- Assign each canonical case a reconciliation state.
- Suggested states:
  - MATCHED_SETTLED
  - SUPPORT_ONLY
  - FINANCE_ONLY
  - CLOSED_WITHOUT_PAYOUT
  - FINANCE_PENDING
  - AMOUNT_REVIEW
  - DUPLICATE_OR_CONFLICT
  - ESCALATED
  - UNLOGGED_SHADOW_CASE
- Allow filtering and searching.
- Allow exporting the current action queue as CSV.

C. Prioritized Action Queue
Create a deterministic, explainable priority score. It can consider:
- Open escalation.
- Days open.
- Support closed but Finance unpaid.
- Missing handoff.
- Pending payout age.
- Multiple escalations.
- High refund amount.
- Missing reference or incomplete information.

For every case show:
- Risk/priority level.
- Exact reason codes.
- Supporting evidence.
- Responsible team.
- Recommended next action.
- Suggested communication.
- Whether human review is required.

Do not present a black-box score without an explanation. Store the score components.

D. Case Investigation View
For a selected refund:
- Show Support record.
- Show Finance record.
- Show related escalations.
- Show normalized lifecycle timeline.
- Highlight disagreements.
- State the likely failure mode.
- Provide the recommended next operational step.
- Provide a safe response draft for the travel agent.

Do not claim a refund was paid unless the Finance data supports it. Generated replies must avoid promising dates or payouts not evidenced by the data.

E. Omnichannel Intake Demonstration
Use the informal RF-1098 and RF-1099 examples and allow custom pasted messages.

The intake assistant should:
- Extract agent, route, approximate request/cancellation date, reference number and issue.
- Mark uncertain or missing fields.
- Avoid inventing values.
- Create a proposed canonical intake record.
- Produce an acknowledgement that confirms receipt but does not promise payout.
- Route incomplete/high-risk cases for manual review.
- Support Hinglish input reasonably.

Use deterministic parsing and validation for critical fields. If an LLM integration is optional, make the application work fully without an API key. Clearly show where AI adds value versus where deterministic rules protect correctness.

F. AI Operations Copilot
If feasible, add a grounded natural-language investigation interface supporting questions such as:
- Why is RF-XXXX at risk?
- Which closed Support tickets have no completed payout?
- What are the oldest pending payouts?
- Draft an update for this agent.
- Summarize the June backlog.

The copilot must answer only from the reconciled dataset, cite the relevant ticket IDs/metrics and say when the data is insufficient. Do not require paid services for the default demo.

G. Data Quality and Auditability
- Data-quality summary.
- Normalization log.
- Duplicate/conflict report.
- Metric definitions.
- Downloadable reconciliation output.
- Visible “observed vs inferred” labels.
- Timestamp/data-snapshot note.
- No hidden manual constants that change the findings.

PHASE 3 — OPERATING MODEL

Design a credible no-new-headcount workflow.

Use a single canonical refund record with an explicit state machine, for example:
INTAKE_CAPTURED
→ VALIDATED
→ FINANCE_RECEIVED
→ PAYOUT_REVIEW
→ PAYOUT_INITIATED
→ SETTLED or REJECTED
→ AGENT_NOTIFIED

Include:
- Required fields and ownership.
- Handoff acknowledgement.
- SLA timers and ageing alerts.
- Exception queue.
- Automated status communications.
- Deduction transparency.
- Reconciliation controls.
- Human review for disputes, high-risk cases and policy exceptions.
- Failover/escalation rules.

Do not recommend automatic movement of money based solely on AI output. AI may classify, summarize, extract and draft; payout execution must remain policy-controlled and auditable. If suggesting an automation threshold, label it as a pilot policy requiring Finance/Risk approval—not an established fact.

PHASE 4 — THREE-PAGE EXECUTIVE PDF

Produce a genuinely polished PDF of no more than three pages.

Suggested structure:

Page 1:
- Executive diagnosis.
- A concise evidence table.
- Monthly volume/escalation trend.
- Three or four root operational failure modes.
- Facts clearly separated from hypotheses.

Page 2:
- Reconciliation findings.
- Operational failure matrix.
- Shadow cases RF-1098/RF-1099.
- What needs validation.
- Limitations of the provided snapshot.

Page 3:
- Target operating model.
- Prototype and why this slice was selected.
- Automation-versus-human trade-offs.
- 30-day pilot.
- One or two primary metrics with definitions and realistic targets.

Formatting requirements:
- Exactly three pages maximum.
- Professional, modern and readable.
- No tiny text.
- No clipped tables or charts.
- No decorative filler.
- Use concise language.
- Confirm the generated PDF’s page count.
- Render every page to an image and visually inspect it before completion.
- Ensure all reported figures are generated from the analysis outputs.
- Use “Prepared by Sahil Gumber” appropriately.
- Do not call synthetic data real production data.

Choose realistic metrics. Prefer:
1. Escalations per 100 refund requests.
2. Percentage of cases breaching the handoff or payout-status-update SLA.

If setting a target, distinguish:
- calculated baseline;
- proposed 30-day pilot target;
- assumptions behind the target.

PHASE 5 — PROMPT HISTORY

Create an honest, well-organized PROMPT_HISTORY.md.

Include:
- The actual prompts used during this upgrade.
- What each prompt was intended to accomplish.
- Important corrections or verification prompts.
- Examples of AI output that were rejected or constrained.
- How hallucination and unsafe operational recommendations were prevented.

Do not fabricate a fake historical conversation. Clearly label:
- prompts recovered from the original submission;
- prompts used during this upgrade;
- terminal/Codex implementation instructions.

Include this master prompt as part of the upgrade history.

PHASE 6 — DOCUMENTATION AND PACKAGING

Create:
- README.md
- requirements.txt or pyproject.toml
- .env.example if relevant
- Clear setup/run instructions
- Architecture overview
- Metric definitions
- Data dictionary
- Limitations and assumptions
- Test instructions
- Screenshots of the upgraded application
- A short demo walkthrough/script
- FINAL_SUBMISSION_EMAIL.md

The application should run with something simple like:
pip install -r requirements.txt
streamlit run app.py

Use relative paths and make the package portable. Avoid hard-coded machine paths.

Testing requirements:
- Unit tests for normalization, reconciliation and priority scoring.
- Integration/smoke test for loading the supplied workbook.
- Validate the expected sheet names and columns.
- Test malformed dates, IDs, blanks and duplicates.
- Verify safe response drafting.
- Verify all main app views load.
- Run tests and include the exact results in a verification report.
- Never state tests passed unless they actually ran successfully.

PACKAGE STRUCTURE

Create a final directory similar to:

final_submission/
├── BharatTrip_AI_Operations_Updated_WriteUp.pdf
├── BharatTrip_AI_Operations_Updated_Submission.zip
├── PROMPT_HISTORY.md
├── README.md
├── FINAL_SUBMISSION_EMAIL.md
├── VERIFICATION_REPORT.md
├── screenshots/
└── source/

The ZIP should contain the runnable source, dataset if redistribution is appropriate for the assessment, requirements, documentation and tests. Do not unnecessarily duplicate large build/cache folders.

Also create:
- A SHA-256 checksum list for final deliverables.
- A concise changelog comparing the original and upgraded submissions.
- A file manifest.

GIT AND DEPLOYMENT

- Work on a new branch named upgraded-submission-dec-2026.
- Preserve the original submission/history.
- Commit logical checkpoints with clear messages.
- Do not force-push, rewrite history or expose secrets.
- If deployment credentials and an established deployment configuration already exist, deploy the updated app and verify the public URL.
- If deployment requires authentication, payment or new account creation, stop only that deployment step and keep the complete local deliverable ready.
- Do not include temporary or unverified deployment links in the final email.
- Do not send any email or submit anything to TravClan.

FINAL SUBMISSION EMAIL

Draft a concise email explaining that:
- I previously submitted the assessment on 10 November 2026.
- After receiving the new assessment email, I revisited and substantially strengthened the work.
- The updated version improves reproducibility, explainability, operational safety and usability.
- The attachments and stable repository/demo links are included.
- I remain strongly interested in the role.

Do not sound defensive and do not criticize the earlier submission.

QUALITY BAR

The reviewers should see:
- Strong operational judgment.
- Excellent data reconciliation.
- Appropriate use of AI.
- Awareness of AI limitations.
- Safe automation design.
- Reproducible metrics.
- Clear executive communication.
- A prototype that an operations team could genuinely use.

Avoid:
- Generic chatbot demos.
- Unsupported causal claims.
- Fake precision.
- Unexplained AI scoring.
- Automatic payout promises.
- Excessively flashy design.
- Dense consulting language.
- Broken temporary links.
- Claims that cannot be reproduced.

AUTONOMOUS EXECUTION

Do not repeatedly ask me questions. Make reasonable, documented assumptions. Only stop for a genuinely blocking issue such as missing source data or required authentication.

At completion, print:
1. What was built.
2. The verified final metrics.
3. Corrections made to the original analysis.
4. Test results.
5. PDF page count and visual inspection status.
6. Exact final file paths.
7. Git branch and commit hashes.
8. Deployment status and URL, if verified.
9. Anything I must manually review before sending. go
