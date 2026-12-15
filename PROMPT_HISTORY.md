# AI Prompt History & Working Notes

This is my working log for the BharatTrip refund-operations assessment. The prompt excerpts below are condensed from my working notes; they are not a complete chat transcript. I used AI to explore the workbook, develop prototype code and challenge the analysis. The outcome notes reflect the **verified final analysis**; preliminary AI suggestions were checked against the supplied workbook before use in the write-up.

## 1. Understand the task

> I'm assigned a take-home screening task for BharatTrip (a B2B travel company). Agents cancel bookings and ask for refunds. Two separate teams handle this: Support tracks requests in one sheet, Finance pays out and tracks in another sheet. Can you extract the core deliverables, constraints, and evaluate what leadership is really asking for here? Be direct—no fluff.

**Purpose:** Identify the diagnosis, no-new-headcount operating model, prototype and measurement plan.

## 2. Inspect the workbook

> Write a quick Python script using pandas to inspect `BharatTrip_Refund_Data_final (5).xlsx`. Load all sheets, print out column headers, row counts, null values, and check for basic hygiene issues like duplicate IDs or weird formatting.

**Verified outcome:** `Support_Tracker` has 755 rows, `Finance_Tracker` 689, and `Escalations` 155. The final parser validates sheets and columns, normalizes identifiers and preserves raw rows. Support has 22 duplicate normalized IDs, including 12 exact duplicate rows and 10 conflicting requested amounts. Finance has nine duplicate normalized IDs.

## 3. Test the volume hypothesis

> Group Support requests, Finance payouts, and Escalations by month from February to June 2026. Parse the dates carefully by dates. Show me the monthly counts side-by-side so we can see the exact trajectory.

**Verified outcome:** The final write-up uses unique normalized Support IDs by request month, unique completed Finance IDs by processing month, and escalation **rows** by raised month. June has 142 requests, 86 completed payout events and 75 escalation events: 52.8 escalations per 100 requests. February escalation logging had not begun, so its zero is not a comparable baseline. The extract does not establish why an individual agent escalated.

## 4. Reconcile the trackers

> Start by writing a script to normalize the ticket IDs, deduplicate both sheets, and do a full outer join between Support_Tracker and Finance_Tracker. Also find out how many tickets exists in total? How many exist ONLY in Support? How many exist ONLY in Finance? And how many of the total escalations match these missing tickets?

**Verified outcome:** There are 759 canonical valid RF references: 664 in both Support and Finance, 69 Support-only, 16 Finance-only, and 10 present only in Escalations. Another 19 escalation rows have no linkable RF and are not assigned invented IDs. A Support-only case is a missing tracker handoff **signal**, not proof of what happened outside the sheets.

## 5. Investigate the June payout queue

> Look closely at `Finance_Tracker` across the months. Check `Approved By`, `Payout Status`, and `Remarks`. Is there an approval bottleneck? Did someone leave or stop approving in June?

**Verified outcome:** 58 cases are marked `Pending Payout` at the 30 June snapshot. Approval activity changes in mid-June, but the workbook has no attendance, delegation, policy or bank-settlement evidence. I rejected the suggestion that a named person's absence caused the queue. The recommended control is a named owner and backup with an auditable exception queue, subject to Finance validation.

## 6. Check the informal examples

> Search the Excel workbook specifically for RF-1098 and RF-1099 across all sheets. Are they in Support? Are they in Finance? Where do they show up?

**Verified outcome:** RF-1098 and RF-1099 occur in Escalations only, with no matching Support or Finance row. The WhatsApp and email messages are examples in the task brief. The extract cannot prove whether an earlier message was received, acknowledged or lost.

## 7. Compare requested, paid and deducted amounts

> Compare `Refund Amount (INR)` in Support against `Amount Paid (INR)` + `Deduction (INR)` in Finance for overlapping tickets. How many have differences, and what do the remarks say?

**Verified outcome:** Ten Support IDs have conflicting duplicate requested amounts. Three cases once treated as unexplained short payments—RF-1041, RF-1368 and RF-1435—are in that set, so their requested amount needs source review. Among the representative completed rows, 50 amount gaps are arithmetically covered by recorded deductions. Arithmetic does not prove that a deduction follows policy; no policy was supplied.

## 8. Design the operating model

> Let's design the target operating model for BharatTrip refunds. Keep the zero-headcount constraint front and center. We need a Single Source of Truth (SSOT) instead of two sheets. What should the lifecycle states be? Replace 'Closed' with real states so agents don't get misled. Create an explicit trade-off table: what do we automate, and what do we keep manual?

**Decision after review:** Use one canonical record with explicit intake, validation, Finance acknowledgement, review, initiation, settlement or rejection, and agent-notification states. Automate extraction, reconciliation alerts and safe drafting. Finance retains policy decisions and payout authority. I rejected the INR 25,000 auto-approval suggestion because the workbook supplies no such policy or approval threshold.

## 9. Select the prototype slice

> The brief says: 'A rough prototype that solves the right problem beats a slick one that solves the wrong problem. We care that it runs and that the choice of what to build shows judgement.' What slice of the problem should we build to show real operational judgement? Option A: An AI chatbot for agents to ask refund questions. Option B: A reconciliation script that joins the sheets and finds dropped tickets. Option C: A dual tool: (1) An intake parser that ingests messy Hinglish WhatsApp/Email messages, creates canonical RF-IDs, and drafts transparent replies; and (2) an automated cross-tracker reconciliation engine with a visual UI.

**Decision after review:** Build the reconciliation workbench and intake demonstration together, then add case investigation, a deterministic action queue and grounded query templates. Intake proposes a local record for human validation; it does not claim to have created an operational ticket.

## 10. Build and constrain the prototype

> Write `ai_intake_agent.py`. It should take unstructured text—including colloquial Hinglish—and extract travel agent, route, intent, urgency and wait duration. Assign a canonical ticket ID. Draft an immediate, professional outbound reply with tracking reference and 24-48h turnaround time.

> Write `reconciler.py` to ingest the Excel file, clean IDs, do the outer join, categorize the records, and export summary stats.

> Build a clean, high-density HTML frontend that runs offline in a browser. Include summary numbers, a searchable reconciliation table, CSV export, an interactive message parser and a 30-day scorecard.

**Corrections in the final implementation:** The current `ops.py` contains validated parsing, reconciliation, scoring, safe drafts and bounded copilot queries. `app.py` provides seven read-only Streamlit views; `docs/` is a static browser mirror. The intake parser does **not** invent missing fields, issue an operational RF number or promise a 24–48-hour payout or response. Priority reasons and source evidence are visible per case.

## 11. Prepare and verify the executive brief

> Write a Python script using ReportLab to generate `BharatTrip_AI_Operations_WriteUp.pdf`. Strict requirement: it must be exactly 3 pages. Page 1: problem definition, macro volume table and why flat volume plus surging complaints needs investigation. Page 2: tracker reconciliation, RF-1098 and RF-1099, and what needs validation. Page 3: operating model, automation versus manual trade-offs, prototype scope and 30-day scorecard.

**Final verification:** `make_pdf.py` uses the same analysis function as the app, generates a three-page PDF, and all pages were rendered and visually inspected. The write-up labels observed facts, hypotheses and proposed pilot targets. The test and metric commands are recorded in `VERIFICATION_REPORT.md`.

## How AI output was checked

I recalculated reported figures from the workbook using `python analyze.py` and tested normalization, reconciliation and safe drafting with `python -m pytest -q`. I rejected preliminary monthly counts with inconsistent denominators, a causal claim about an individual approver, three purported confirmed short payments, a fixed deduction rule, automatic approval of payouts under INR 25,000 and response drafts promising unevidenced dates. The shipped prototype requires no LLM API key; critical IDs, dates, joins, scores and responses follow deterministic rules and retain source evidence.
