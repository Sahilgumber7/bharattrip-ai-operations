# BharatTrip Refund Operations Control Tower

Prepared by Sahil Gumber. This is a **read-only assessment prototype** on the supplied **synthetic, anonymised** workbook, whose stated snapshot is **30 June 2026**. It neither executes payouts nor sends communications.

## One-line view

```bash
pip install -r requirements.txt && streamlit run app.py
```

On PowerShell, run the two commands separately. Open the local URL printed by Streamlit. The workbook is bundled as `BharatTrip_Refund_Data.xlsx`; keep it beside `ops.py`.

The `docs/` folder is a read-only static mirror built from the same analysis function for public browser review. It does not run Streamlit or connect to operational systems. Regenerate it with `python build_live_demo.py`; verify it locally with `python verify_live_demo.py` after installing `requirements-dev.txt`.

## What to demo

1. **Executive Overview:** compare unique Support requests, completed Finance payout events and escalation rows. February escalation logging had not begun.
2. **Reconciliation Workbench:** filter normalized cases and export an action queue.
3. **Action Queue:** inspect additive reason codes and evidence. Scores only set review order.
4. **Case Investigation:** open `RF-1098`, then `RF-1041`. The first is escalation-only; the second has conflicting Support amounts. Raw rows remain visible.
5. **Omnichannel Intake:** paste the Nomad Hinglish message. The parser finds route and uncertainty, proposes a local intake key and drafts an acknowledgement without a payout promise.
6. **Operations Copilot:** ask “Why is RF-1098 at risk?” or “What are the oldest pending payouts?” It uses local query templates and requires no API key.
7. **Data Quality & Operating Model:** inspect normalization, duplicates, metric definitions and the proposed state machine.

## Reproduce and test

```bash
python analyze.py
python make_pdf.py
python -m pytest -q
```

`analysis_outputs/metrics.json`, `monthly_metrics.csv`, `canonical_cases.csv` and `trace.md` are generated from the workbook. `make_pdf.py` uses the same analysis function. Developer test dependencies are in `requirements-dev.txt`.

## Architecture

`ops.py` validates workbook sheets and columns, normalizes IDs and dates, creates one case per valid RF reference, preserves every raw source row, calculates evidence-based exceptions and additive priority components, and powers safe reply/intake/copilot functions. `app.py` provides the seven read-only views. `analyze.py` exports reproducible metrics. `make_pdf.py` builds the executive brief. No LLM, cloud endpoint or secret is required; “copilot” means grounded local query templates, not free-form generative reasoning.

## Metric definitions

- **Canonical cases:** union of valid normalized RF IDs across Support, Finance and Escalations. Unlinked escalation rows are counted in data quality, not assigned an invented ID.
- **Support-only / Finance-only:** valid IDs in just one of those two sheets. An escalation may also exist.
- **Closed without completed payout:** normalized Support status `Closed` and no Finance `Refund Done`. This includes Support-only cases and cases with another Finance status.
- **Current payout backlog:** unique cases with Finance status `Pending Payout` at the snapshot. This is a state count, not proof of approval delay.
- **Escalations per 100 requests:** escalation rows raised in a calendar month divided by unique normalized, deduplicated Support IDs whose request date falls in that month, ×100. This is an event ratio, not a share of cases escalated. February is not comparable because logging began in March.
- **Payout events:** unique Finance IDs with `Refund Done` grouped by `Processed On` month; they are not the same intake cohort as Support requests.
- **Handoff / end-to-end lag:** calendar days from Support Request Date to Finance Received On / Processed On among matched cases with usable dates. Missing handoffs and unpaid cases are excluded from means.
- **Ageing:** calendar days from recorded date to the 30 June 2026 snapshot, never today's date.

## Data dictionary and quality rules

| Source | Key fields | Meaning in prototype |
|---|---|---|
| Support_Tracker | Ticket ID, Agent, Route, Refund Amount, Request Date, Status, Notes | Request and agent-facing state; `Closed` does not prove payout. |
| Finance_Tracker | Ref No, Amount Paid, Deduction, Received On, Processed On, Payout Status, Approved By | Finance state and monetary evidence; `Refund Done` supports a payout claim only with amount and processed date. |
| Escalations | Related Ticket / Ref, Raised On, Complaint, Status, Resolved On | Complaint events; rows without linkable RF remain unassigned. |

IDs normalize whitespace, `RF 1079`, `RF1079` and `(revised)` suffixes. Status and names trim whitespace and fold case; routes uppercase and standardize slashes; dates parse day-first. Conflicting duplicate source rows are retained and flagged. The representative row supports sorting and display, but conflicting financial amounts require review.

## Limits and assumptions

The workbook's `Read_Me` says there is no refund policy or SLA in circulation. The prior INR 25,000 auto-approval threshold therefore has no evidentiary basis and is removed. A proposed one-business-day handoff acknowledgement and two-business-day verified status update are pilot assumptions requiring approval. There is no bank settlement reference, message-delivery log, sign-off authority map or live system access. Approver activity is an observed pattern only. The data cannot establish absence, fault or causality. Ten Support IDs have conflicting duplicate amounts; 19 escalation rows lack a linkable RF. The supplied workbook is included solely for this assessment package.

## Package and history

The original submission remains in Git history. `README_ORIGINAL.md`, `PROMPT_HISTORY_ORIGINAL.md`, `legacy_app.py` and the original PDF/ZIP preserve key original artifacts. The updated package is under `final_submission/`, with screenshots, verification report, manifest, checksums and a draft email. The ZIP contains the runnable source and workbook.
