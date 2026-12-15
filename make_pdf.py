"""Create a three-page executive brief entirely from analysis outputs."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import simpleSplit
from ops import analyze

DEST=Path("final_submission/BharatTrip_AI_Operations_Updated_WriteUp.pdf")
W,H=A4; NAVY=HexColor("#17334A"); TEAL=HexColor("#087F82"); GREY=HexColor("#526477"); PALE=HexColor("#EDF5F6")

def line(c,x,y,text,size=10,bold=False,color=NAVY):
    c.setFillColor(color);c.setFont("Helvetica-Bold" if bold else "Helvetica",size);c.drawString(x,y,text);return y

def para(c,x,y,text,width=490,size=10,leading=14,color=NAVY):
    for chunk in simpleSplit(text,"Helvetica",size,width):
        line(c,x,y,chunk,size,color=color);y-=leading
    return y

def header(c,n,kicker,title):
    c.setFillColor(NAVY);c.rect(0,H-78,W,78,fill=1,stroke=0)
    line(c,42,H-35,"BHARATTRIP  /  REFUND OPERATIONS",10,True,white)
    line(c,42,H-60,title,19,True,white)
    line(c,42,H-101,kicker.upper(),9,True,TEAL)
    c.setStrokeColor(HexColor("#D9E4E8"));c.line(42,46,W-42,46)
    line(c,42,30,"Prepared by Sahil Gumber  ·  Synthetic assessment data snapshot: 30 June 2026",8,color=GREY)
    c.setFont("Helvetica",8);c.drawRightString(W-42,30,f"{n} / 3")
    return H-123

def section(c,y,title):
    line(c,42,y,title,11,True,TEAL);return y-18

def bullet(c,y,label,body):
    line(c,48,y,"•",11,True,TEAL);line(c,62,y,label,10,True);y-=14
    return para(c,62,y,body,485,9.8,13)-10

def build(dest=DEST):
    dest.parent.mkdir(exist_ok=True)
    cases,months,s,raw=analyze()
    june=months[months.month=="2026-06"].iloc[0]
    may=months[months.month=="2026-05"].iloc[0]
    c=canvas.Canvas(str(dest),pagesize=A4)
    c.setTitle("BharatTrip Refund Operations: Diagnosis, Architecture & Measurement")
    y=header(c,1,"Problem definition","The escalation surge")
    y=para(c,42,y,"Leadership's question is why refund escalations rose while intake stayed broadly stable. The workbook shows disconnected Support and Finance trackers, ambiguous 'Closed' labels and an unresolved payout queue. These are operational failure signals, not proof of the cause of any individual escalation.",510,10.2,15)-16
    y=section(c,y,"Macro volume and friction indicators")
    cols=[42,138,222,306,390,475];heads=["Month","Requests*","Payouts**","Escalations","Per 100","Finance in"]
    c.setFillColor(PALE);c.rect(42,y-8,510,25,fill=1,stroke=0)
    for x,h in zip(cols,heads):line(c,x,y,h,8.7,True)
    y-=27
    for r in months.itertuples():
        values=[r.month,str(r.requests),str(r.payouts_done),str(r.escalations),f"{r.escalations_per_100:.1f}",str(r.finance_received)]
        for x,v in zip(cols,values):line(c,x,y,v,9.4,r.month=="2026-06")
        y-=22
    y-=4
    y=para(c,42,y,"* Unique normalized, deduplicated Support IDs by request month. ** Unique completed Finance IDs by processed month. February escalation logging had not begun; its zero is not comparable. These are event-month counts, not cohort conversion.",510,8.8,12,GREY)-18
    y=section(c,y,"Key diagnostic takeaways")
    y=bullet(c,y,"1  Tracker divergence",f"{s['support_only']} Support-only and {s['finance_only']} Finance-only references; {s['closed_without_completed_payout']} Support-closed cases lack a completed Finance payout. Of the latter, {s['closed_pending_overlap']} are also Pending Payout; categories overlap.")
    y=bullet(c,y,"2  Payout status gap",f"{s['pending_payout']} cases are marked Pending Payout at the snapshot; median age is {s['pending_age_median_days']:.0f} days, maximum 26 days. June completed payout events are {june.payouts_done} vs {may.payouts_done} in May.")
    y=bullet(c,y,"3  Shadow intake",f"{s['shadow_cases']} valid RF references occur only in Escalations. {s['malformed_escalation_ids']} escalation rows have no linkable RF, so true shadow demand may be larger.")
    y=bullet(c,y,"4  Status and amount ambiguity","A Support 'Closed' label is not proof of settlement. Duplicate Support rows disagree on requested amounts for 10 IDs; quoted amounts need source review.")
    c.showPage()

    y=header(c,2,"Deep-dive analysis","Where the systems break down")
    y=section(c,y,"Cross-tracker reconciliation matrix")
    y=para(c,42,y,f"{s['support_rows']} Support rows, {s['finance_rows']} Finance rows and {s['escalation_rows']} escalation rows resolve to {s['canonical_cases']} valid canonical RF references: {s['matched']} in both trackers, {s['support_only']} Support-only, {s['finance_only']} Finance-only and {s['shadow_cases']} escalation-only.",510,10,14)-12
    entries=[
        ("Support only",f"{s['support_only']} references","Confirm Finance handoff and correct misleading closed status."),
        ("Closed / unpaid",f"{s['closed_without_completed_payout']} cases","Verify lifecycle state; notify agents only after checking Finance."),
        ("Pending payout",f"{s['pending_payout']} cases","Assign owner; inspect approval and payment evidence."),
        ("Duplicate conflict","10 Support IDs","Review conflicting requested amounts against original evidence."),
        ("Escalation only",f"{s['shadow_cases']} RF IDs","Capture intake, validate identity and route before handoff."),
    ]
    c.setFillColor(PALE);c.rect(42,y-5,510,23,fill=1,stroke=0)
    for x,h in [(47,"Break"),(186,"Observed"),(293,"Next control")]:line(c,x,y,h,9,True)
    y-=29
    for title,count,action in entries:
        line(c,47,y,title,9.4,True);line(c,186,y,count,9.2)
        para(c,293,y,action,252,9.1,12);y-=38
    y-=6
    y=section(c,y,"Two brief examples")
    y=bullet(c,y,"RF-1098 / ESC-592","Nomad Travel, BLR-MAA. Escalation record exists; no Support or Finance row. The original WhatsApp message is in the brief, but this extract cannot show the original receipt or handoff.")
    y=bullet(c,y,"RF-1099 / ESC-587","Peak Journeys, DEL-DXB. Escalation record exists; no Support or Finance row. The email account and intake history need verification.")
    y=section(c,y,"What needs validation with system access")
    y=para(c,42,y,"Three IDs (RF-1041, RF-1368, RF-1435) have conflicting Support amounts. In representative completed rows, 50 gaps are covered arithmetically by recorded deductions; their policy basis needs review. Mid-June approval activity is an observed pattern, not evidence of absence or causation. Check original channel messages, sign-off authority, deduction rules and bank settlement references.",510,9.5,13)
    c.showPage()

    y=header(c,3,"Target solution","Unified lifecycle, no new headcount")
    y=section(c,y,"One record, explicit ownership")
    y=para(c,42,y,"INTAKE_CAPTURED → VALIDATED → FINANCE_RECEIVED → PAYOUT_REVIEW → PAYOUT_INITIATED → SETTLED / REJECTED → AGENT_NOTIFIED",510,9.8,14)-10
    y=bullet(c,y,"Support owns intake","Capture agent, channel, original message, route, dates, RF reference and acknowledgement. Require Finance recipient and acknowledgement timestamp at handoff.")
    y=bullet(c,y,"Finance owns payout evidence","Record eligibility decision, itemized deductions, approver, payout reference, initiated and settled timestamps. Reconcile daily against Support state.")
    y=bullet(c,y,"Exception handling","Queue missing handoffs, stale status, amount conflicts and open complaints. Route overdue items to a lead and backup owner; audit every decision.")
    y=bullet(c,y,"AI boundary","Use extraction, classification, summaries and drafts. Send only verified status updates. Human Finance/Risk authority controls policy exceptions, disputes and money movement. No automatic approval threshold is established by the supplied data.")
    y=section(c,y,"Built prototype: scope and judgement")
    y=para(c,42,y,"The local Streamlit app joins all three trackers, explains each priority score, preserves raw rows, investigates individual cases, parses Hinglish intake and drafts safe replies. Its copilot uses grounded query templates, needs no API key and makes no live status or payout claim.",510,9.8,14)-12
    y=section(c,y,"30-day pilot scorecard · proposed, not company policy")
    y=bullet(c,y,"Primary — escalations per 100 requests",f"Baseline: {june.escalations}/{june.requests} × 100 = {june.escalations_per_100:.1f} in June. Pilot target: ≤35 per 100, conditional on comparable logging and request mix; review weekly rather than treating one month as causal proof.")
    y=bullet(c,y,"Secondary — status-update breach rate","No baseline: the workbook lacks message timestamps and an SLA. Instrument first. Proposed pilot rule: acknowledge handoff within one business day and give a verified status update within two business days; aim for <10% breach after measurement begins.")
    y=para(c,42,y,"Pilot sequence: week 1 validate rules and timestamp fields; week 2 run the exception queue in parallel; weeks 3–4 send reviewed updates and audit a sample of state transitions. No new headcount assumed; team leads assign backups within existing capacity.",510,9.4,13,GREY)
    c.save()
    return dest

if __name__=="__main__":print(build())
