# Verification report

**Snapshot:** 30 June 2026, per workbook `Read_Me`. **Run date:** 14 December 2026. **Data:** supplied synthetic, anonymised assessment workbook, SHA-256 `0C5DA48DA23EE0E2516C0818BCFB6288F40AE8A66BDB8B57DC60C558CF7C5A6D`.

## Commands and results

| Check | Exact command | Result |
|---|---|---|
| Unit, workbook integration, malformed/duplicate fixture and seven-view Streamlit smoke tests | `python -m pytest -q` | **6 passed in 33.05s** (latest source run). |
| Metric export | `python analyze.py` | Completed; wrote `analysis_outputs/` CSV, JSON and trace. |
| PDF generation | `python make_pdf.py` | Completed; generated updated PDF. |
| PDF page count | PyMuPDF / pypdf page read | **3 pages**. |
| PDF visual inspection | Rendered all pages to `final_submission/pdf_review/page_*.png` and viewed each image | Readable, no clipped content or overflow. |
| Browser capture | Local Streamlit + headless Chromium/Playwright | Captured five app views in `final_submission/screenshots/`. |
| Static browser demo | `python build_live_demo.py` then `python verify_live_demo.py` | 759 cases generated; **7 core browser assertions passed, 0 page errors** in a fresh Chromium context. |
| Public reviewer journey | Fresh Chromium context with no signed-in session | GitHub Pages loaded and RF-1098 investigation worked; branch, PDF, ZIP, prompt history and screenshot URLs each returned HTTP 200 without authentication. |
| Repository branch | `git ls-remote origin refs/heads/upgraded-submission-dec-2026` and HTTP GET of branch URL | Remote branch exists; GitHub URL returned HTTP 200. |
| Portable ZIP smoke test | Extract ZIP to a temporary directory, run `python -m pytest -q` inside extracted `source/` | An earlier package passed all 6 tests. The latest extracted-ZIP run timed out after 90 seconds on this machine; no pass is claimed for that run. ZIP integrity and SHA-256 checks passed. |

## Reproduced metrics

| Metric | Result | Definition |
|---|---:|---|
| Support / Finance / escalation rows | 755 / 689 / 155 | Raw source rows. |
| Canonical RF cases | 759 | Union of valid normalized IDs across the three trackers. |
| In both Support and Finance | 664 | Tracker intersection. |
| Support-only / Finance-only | 69 / 16 | Tracker set differences. |
| Escalation-only RF cases | 10 | Neither Support nor Finance. |
| Unlinked escalation rows | 19 | No valid RF reference; not assigned invented IDs. |
| Support Closed without Finance Refund Done | 87 | Overlaps Support-only and pending categories. |
| Closed/unpaid also Pending Payout | 12 | Intersection of the 87 closed/unpaid and 58 pending; do not add categories. |
| Pending payout / open escalation rows | 58 / 85 | At snapshot. |
| Support duplicate IDs / exact duplicate rows | 22 / 12 | Duplicate normalized IDs / whole identical rows. |
| Finance duplicate IDs / exact duplicate rows | 9 / 0 | Revised suffix normalized to same ID. |
| Agent / route disagreements after normalization | 0 / 0 | Case and whitespace normalized; original values remain available. |
| Handoff mean | 2.48 calendar days, n=664 | Matched cases with request and received dates. |
| End-to-end processed mean | 6.26 calendar days, n=571 | Matched completed cases with request and processed dates. |
| Pending payout median age | 3 days | Finance received date to snapshot. |
| Open escalation median age | 12 days | Raised date to snapshot. |

The 50 completed amount gaps in the selected representative rows are arithmetically covered by recorded deductions. Ten Support IDs have conflicting duplicate requested amounts, including `RF-1041`, `RF-1368` and `RF-1435`. Their requested amount is unresolved from this extract. Recorded deduction arithmetic does not establish policy validity.

## Monthly event counts

| Month | Unique Support requests | Unique completed payouts by processing month | Escalation rows | Escalations per 100 requests |
|---|---:|---:|---:|---:|
| Feb 2026 | 144 | 100 | 0 | 0.0* |
| Mar 2026 | 152 | 154 | 23 | 15.1 |
| Apr 2026 | 147 | 135 | 26 | 17.7 |
| May 2026 | 148 | 108 | 31 | 20.9 |
| Jun 2026 | 142 | 86 | 75 | 52.8 |

\* Escalation logging began in March; February is not a comparable baseline. Payout counts here use **Processed On**; a payout received in one month can be processed in another.

## Definition and evidence checks

- June has 142 unique Support intake IDs and 75 escalation rows, or 52.8 escalation events per 100 requests. This is not the probability that a case escalated.
- There are 86 unique completed Finance IDs with a June **Processed On** date. Cohort and event-month payout counts are distinct.
- Conflicting Support amounts mean the three named cases cannot be treated as confirmed short payments. The system flags those IDs and preserves raw rows.
- The supplied `Read_Me` documents no refund policy or SLA. An INR 25,000 auto-approval threshold, fixed INR 3,500 deduction or strict turnaround promise would be unsupported.
- Approval activity stopping after mid-June is an observed pattern. The data does not show an employee absence, a missing delegation rule or a causal chain to escalations.
- RF-1098 and RF-1099 are observed only in Escalations; no Support or Finance row exists. The message and channel descriptions come from the task brief, and the actual intake handling cannot be verified in this extract.

## Residual limits

No live bank settlement, message-delivery, policy, SLA or role-authority logs were supplied. The app is read-only and locally runnable. Scores order human review and are not claims of causality or authorization to move money. The status-update breach metric has no baseline; the proposed pilot must instrument it first.

**Deployment:** The read-only static mirror was deployed to Vercel project `snappy-onyx-6xkz0nt` (deployment `dpl_8AX2Ht7gxBLUFAdvfcZrZaLCbPEM`). Its production URL, `https://snappy-onyx-6xkz0nt-sahilgumber7s-projects.vercel.app/`, loaded without Vercel authentication in a fresh Chromium context; RF-1098 investigation worked and `data.json` returned HTTP 200. GitHub Pages is a verified fallback at `https://sahilgumber7.github.io/bharattrip-ai-operations/`. Both hosted views are static, read-only mirrors; the full Streamlit app runs from the ZIP and branch.

## Safety audit

The final source and ZIP were scanned for `.env` files, private-key filenames, token/credential filenames, Python caches, common credential formats and absolute personal filesystem paths; no matches were found. The Streamlit app has only two CSV download buttons and no operation that writes to a tracker, sends a message or initiates a payout. The static mirror reads a generated JSON snapshot and likewise has no backend or mutable operations. This is a source/package inspection, not a security certification.
