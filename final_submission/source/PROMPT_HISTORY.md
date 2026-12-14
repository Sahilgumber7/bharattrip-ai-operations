# AI prompt history — upgraded submission

This log distinguishes recovered material from the current upgrade. It does not reconstruct unseen chats. The full original prompt diary is preserved verbatim in [`PROMPT_HISTORY_ORIGINAL.md`](PROMPT_HISTORY_ORIGINAL.md). The complete upgrade master prompt is copied into [`UPGRADE_MASTER_PROMPT.md`](UPGRADE_MASTER_PROMPT.md). The active upgrade used one user master prompt and one user correction; subsequent coding and verification were tool actions, not fabricated chat prompts.

## 1. Prompts recovered from the original submission

These are **recovered text**, not prompts sent again during this upgrade. The original file contains the full versions and original working notes.

| Recovered prompt excerpt | Intended purpose | Upgrade finding |
|---|---|---|
| “Write a quick Python script using pandas to inspect `BharatTrip_Refund_Data_final (5).xlsx`.” | Inspect schema and hygiene. | Rebuilt this as validated loading and reproducible exports. |
| “Group Support requests, Finance payouts, and Escalations by month from February to June 2026.” | Diagnose volume trend. | The old table mixed row, cohort and event-month definitions; recalculated unique IDs and processing-month payouts. February escalation logging was absent. |
| “Normalize the ticket IDs, deduplicate both sheets, and do a full outer join.” | Find tracker gaps. | 69 Support-only and 16 Finance-only are reproduced once revised Finance references are normalized. Escalation-only references are now included separately. |
| “Check `Approved By`, `Payout Status`, and `Remarks`. Is there an approval bottleneck?” | Explore June slowdown. | Approval activity is a pattern; absence, delegation rules and individual causation cannot be inferred. |
| “Compare `Refund Amount (INR)` in Support against `Amount Paid (INR)` + `Deduction (INR)` in Finance.” | Test amount discrepancies. | Three named cases have conflicting Support amounts; they cannot be called confirmed short payments. |
| “Write `ai_intake_agent.py` ... assign a canonical ticket ID ... with tracking reference and 24-48h turnaround time.” | Prototype intake. | The new intake gives a *proposed local key* and no payout or update-time promise. |

## 2. Actual master prompt used for this upgrade

**Source:** user instruction in this Codex session, 14 December 2026. The master prompt opened:

> You are upgrading my existing TravClan AI Operations Associate take-home submission. Work autonomously and finish the complete deliverable package. Do not stop after analysis or give me instructions—inspect, implement, test and produce the final files.

> DEADLINE: Everything must be ready before 3:00 PM IST tomorrow, 15 December 2026.

The prompt supplied the GitHub repository URL, original deliverables, workbook sheet names and approximate row counts. It explicitly required six phases:

> PHASE 1 — AUDIT THE ORIGINAL WORK

> Before implementing improvements: 1. Inspect the workbook, existing source code, original write-up and prompt history. 2. Recalculate every number in the original submission directly from raw data. 3. Build reproducible analysis scripts so every reported metric can be traced to code. 4. Identify any unsupported or overly confident claims. 5. Clearly separate: directly observed facts; calculated findings; reasonable hypotheses; operational assumptions; recommendations. 6. Never fabricate evidence, company policies, thresholds, causality or AI capabilities. 7. If a previous claim cannot be reproduced exactly, correct it everywhere.

> Do not present correlation as confirmed causation. For example, if approval activity stops after a certain date, describe it as an observed pattern requiring validation—not proof that a particular employee caused the bottleneck.

> PHASE 2 — BUILD THE UPGRADED PROTOTYPE

> This must not merely be a prettier dashboard. Turn it into a credible, explainable Refund Operations Control Tower that helps Support and Finance determine: Which refund cases need attention? Why was each case flagged? Where did the operational lifecycle break? What should happen next? What can safely be communicated to the travel agent?

> Create a deterministic, explainable priority score. ... For every case show: Risk/priority level; Exact reason codes; Supporting evidence; Responsible team; Recommended next action; Suggested communication; Whether human review is required.

> Do not claim a refund was paid unless the Finance data supports it. Generated replies must avoid promising dates or payouts not evidenced by the data.

> Use deterministic parsing and validation for critical fields. If an LLM integration is optional, make the application work fully without an API key. Clearly show where AI adds value versus where deterministic rules protect correctness.

> The copilot must answer only from the reconciled dataset, cite the relevant ticket IDs/metrics and say when the data is insufficient. Do not require paid services for the default demo.

> PHASE 3 — OPERATING MODEL

> Use a single canonical refund record with an explicit state machine ... Include required fields and ownership; handoff acknowledgement; SLA timers and ageing alerts; exception queue; automated status communications; deduction transparency; reconciliation controls; human review for disputes, high-risk cases and policy exceptions; failover/escalation rules.

> Do not recommend automatic movement of money based solely on AI output. AI may classify, summarize, extract and draft; payout execution must remain policy-controlled and auditable. If suggesting an automation threshold, label it as a pilot policy requiring Finance/Risk approval—not an established fact.

> PHASE 4 — THREE-PAGE EXECUTIVE PDF

> Produce a genuinely polished PDF of no more than three pages. ... Confirm the generated PDF’s page count. Render every page to an image and visually inspect it before completion. Ensure all reported figures are generated from the analysis outputs. Use “Prepared by Sahil Gumber” appropriately. Do not call synthetic data real production data.

> PHASE 5 — PROMPT HISTORY

> Create an honest, well-organized PROMPT_HISTORY.md. Include: The actual prompts used during this upgrade. What each prompt was intended to accomplish. Important corrections or verification prompts. Examples of AI output that were rejected or constrained. How hallucination and unsafe operational recommendations were prevented. Do not fabricate a fake historical conversation. Clearly label: prompts recovered from the original submission; prompts used during this upgrade; terminal/Codex implementation instructions. Include this master prompt as part of the upgrade history.

> PHASE 6 — DOCUMENTATION AND PACKAGING

> Create README.md, requirements.txt or pyproject.toml, .env.example if relevant, setup/run instructions, architecture overview, metric definitions, data dictionary, limitations and assumptions, test instructions, screenshots, demo walkthrough/script, FINAL_SUBMISSION_EMAIL.md, SHA-256 checksum list, changelog and file manifest.

> GIT AND DEPLOYMENT: Work on a new branch named upgraded-submission-dec-2026. Preserve the original submission/history. Commit logical checkpoints with clear messages. Do not force-push, rewrite history or expose secrets. If deployment credentials and an established deployment configuration already exist, deploy the updated app and verify the public URL. ... Do not send any email or submit anything to TravClan.

> AUTONOMOUS EXECUTION: Do not repeatedly ask me questions. Make reasonable, documented assumptions. Only stop for a genuinely blocking issue such as missing source data or required authentication.

> At completion, print: 1. What was built. 2. The verified final metrics. 3. Corrections made to the original analysis. 4. Test results. 5. PDF page count and visual inspection status. 6. Exact final file paths. 7. Git branch and commit hashes. 8. Deployment status and URL, if verified. 9. Anything I must manually review before sending. go

The passages above are **exact excerpts**, in the original order, with omitted sections indicated by the section summaries and ellipses. The complete master prompt is included in `UPGRADE_MASTER_PROMPT.md`.

## 3. Actual follow-up prompt during this upgrade

> do not mail until i approve anything you got it?

**Purpose and response:** The user clarified the approval boundary. The email is a draft file only. No mail, submission or message to TravClan was sent.

## 4. Codex implementation and verification actions

These were terminal/tool actions prompted by the master instruction, not additional user prompts: clone the repository; read the original workbook, code, brief, PDF and prompt log; normalize revised Finance references; write `ops.py`, `app.py`, `analyze.py` and `make_pdf.py`; run `python analyze.py`, `python -m pytest -q`; render the PDF to images; capture local browser screenshots.

**Corrections applied to AI-generated proposals:** Rejected the original claim that a named approver's absence caused the backlog; rejected a fixed INR 25,000 auto-approval policy and a fabricated INR 3,500 deduction; rejected payout promises and claims that an intake key had been saved; rejected the three purported unexplained short payments because the Support rows conflict. All these are now either flagged for validation, removed or drafted conservatively.

**Guardrails:** Critical IDs, dates, joins, amounts and scores are deterministic code. Raw rows are retained. The copilot uses bounded query templates and explicitly says when a question exceeds the snapshot. Every figure in the PDF comes from `analyze()`. No paid LLM or external API is called by the prototype.
