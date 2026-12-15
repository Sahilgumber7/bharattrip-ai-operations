# Upgrade changelog

| Area | Original submission | Upgraded submission |
|---|---|---|
| Data analysis | Static figures and first-row joins in several views | Validated workbook contract, normalized revised IDs, reproducible CSV/JSON metric trace, explicit denominators and snapshot dates |
| Diagnosis | Approver-caused “freeze” and short-payment claims stated as fact | Observed patterns separated from hypotheses; conflicting amounts flagged for source review |
| Intake | Generated RF-like IDs and fixed deduction heuristic | Proposed local intake key, missing-field review and safe acknowledgement with no invented policy or payout date |
| Reconciliation | Single discrepancy label | Canonical case state, raw rows, duplicate report, ageing and overlapping exceptions |
| Prioritization | Dashboard counts | Deterministic additive score with reason codes, evidence, owner, next action, human review and CSV export |
| Investigation | Limited table view | Per-case raw Support/Finance/Escalation evidence, timeline and safe draft |
| Copilot | General prototype branding | Grounded local query templates, no API key, bounded answers from snapshot |
| Operating model | Automatic payments at INR 25,000 | Human-controlled payout and policy exceptions; proposed handoff/update timers require approval |
| Executive brief | Three-page static write-up | Regenerated three-page PDF from analysis function, rendered and visually inspected |
| Verification | Limited checks | Unit, workbook integration, all-view smoke test; exact results and screenshots |
| Reviewer access | Temporary old HTML URL | Read-only static mirror of the same reconciled snapshot prepared for a stable public host; local Streamlit remains the source prototype |
