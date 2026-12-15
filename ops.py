"""Reproducible, read-only analysis of the supplied 30 June 2026 extract."""
from __future__ import annotations

import hashlib
import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
WORKBOOK = ROOT / "BharatTrip_Refund_Data.xlsx"
SNAPSHOT = pd.Timestamp("2026-06-30")  # Read_Me, not a live clock.
SHEETS = {
    "Support_Tracker": ["Ticket ID", "Agent", "Route", "Refund Amount (INR)", "Request Date", "Last Updated", "Status", "Handled By", "Channel", "Notes"],
    "Finance_Tracker": ["Ref No", "Agent Name", "Sector", "Amount Paid (INR)", "Deduction (INR)", "Received On", "Processed On", "Payout Status", "Approved By", "Remarks"],
    "Escalations": ["Escalation ID", "Raised On", "Related Ticket / Ref", "Raised By", "Agent / Team", "Channel", "Complaint", "Status", "Resolved On", "Days Open"],
}


def norm_id(value):
    if pd.isna(value):
        return None
    m = re.fullmatch(r"\s*RF\s*[- ]?\s*(\d+)(?:\s*\(revised\))?\s*", str(value), re.I)
    return f"RF-{int(m.group(1)):04d}" if m else None


def norm_text(value):
    return " ".join(str(value).strip().split()).casefold() if pd.notna(value) else ""


def norm_route(value):
    s = re.sub(r"\s+", "", str(value).upper()) if pd.notna(value) else ""
    return s.replace("/", "-")


def parse_date(value):
    if pd.isna(value) or str(value).strip() == "":
        return pd.NaT
    return pd.to_datetime(value, dayfirst=True, errors="coerce")


def load(path=WORKBOOK):
    book = pd.ExcelFile(path)
    missing = (set(SHEETS) | {"Read_Me"}) - set(book.sheet_names)
    if missing:
        raise ValueError(f"Missing sheets: {sorted(missing)}")
    frames = {name: pd.read_excel(book, sheet_name=name) for name in SHEETS}
    for name, columns in SHEETS.items():
        absent = set(columns) - set(frames[name].columns)
        if absent:
            raise ValueError(f"{name} missing columns: {sorted(absent)}")
    return frames


def _records(frame, id_col, dates):
    out = frame.copy()
    out["_row"] = range(2, len(out) + 2)
    out["id"] = out[id_col].map(norm_id)
    for col in dates:
        out[col + "_dt"] = out[col].map(parse_date)
    return out


def _representative(rows, date_col):
    if rows.empty:
        return None
    return rows.sort_values([date_col, "_row"], na_position="first").iloc[-1]


def safe_reply(case):
    ident = case["id"]
    if case["finance_status"] == "refund done" and pd.notna(case["processed_date"]) and pd.notna(case["amount_paid"]):
        return f"We have a Finance record showing refund {ident} processed on {case['processed_date'].date()} for INR {case['amount_paid']:,.0f}. Please check receipt with your payment provider; we can investigate any discrepancy."
    if case["finance_status"] == "declined":
        return f"We have received your query about {ident}. Finance currently records this request as declined. We are checking the reason and will share a verified update."
    return f"We have received your query about {ident}. We are checking the refund record with the responsible team and will share a verified status update. No payout date is confirmed at this stage."


def analyze(path=WORKBOOK):
    raw = load(path)
    s = _records(raw["Support_Tracker"], "Ticket ID", ["Request Date", "Last Updated"])
    f = _records(raw["Finance_Tracker"], "Ref No", ["Received On", "Processed On"])
    e = _records(raw["Escalations"], "Related Ticket / Ref", ["Raised On", "Resolved On"])
    ids = sorted(set(s.id.dropna()) | set(f.id.dropna()) | set(e.id.dropna()))
    cases = []
    for ident in ids:
        sr, fr, er = s[s.id == ident], f[f.id == ident], e[e.id == ident]
        a = _representative(sr, "Last Updated_dt")
        b = _representative(fr, "Processed On_dt")
        support_status = norm_text(a["Status"]) if a is not None else ""
        finance_status = norm_text(b["Payout Status"]) if b is not None else ""
        support_agent = norm_text(a["Agent"]) if a is not None else ""
        finance_agent = norm_text(b["Agent Name"]) if b is not None else ""
        escalation_agent = norm_text(er["Agent / Team"].dropna().iloc[0]) if len(er) and er["Agent / Team"].notna().any() else ""
        support_route = norm_route(a["Route"]) if a is not None else ""
        finance_route = norm_route(b["Sector"]) if b is not None else ""
        escalation_route_match = re.search(r"\b[A-Z]{3}\s*[-/]\s*[A-Z]{3}\b", " ".join(er["Complaint"].dropna().astype(str)), re.I)
        escalation_route = norm_route(escalation_route_match.group()) if escalation_route_match else ""
        agent_disagreement = bool(support_agent and finance_agent and support_agent != finance_agent)
        route_disagreement = bool(support_route and finance_route and support_route != finance_route)
        request_date = a["Request Date_dt"] if a is not None else pd.NaT
        received_date = b["Received On_dt"] if b is not None else pd.NaT
        processed_date = b["Processed On_dt"] if b is not None else pd.NaT
        amount = pd.to_numeric(a["Refund Amount (INR)"], errors="coerce") if a is not None else float("nan")
        paid = pd.to_numeric(b["Amount Paid (INR)"], errors="coerce") if b is not None else float("nan")
        deduction = pd.to_numeric(b["Deduction (INR)"], errors="coerce") if b is not None else float("nan")
        open_esc = er[er["Status"].map(norm_text) == "open"]
        duplicate = len(sr) > 1 or len(fr) > 1
        conflict = duplicate and (sr[["Status", "Refund Amount (INR)"]].drop_duplicates().shape[0] > 1 or fr[["Payout Status", "Amount Paid (INR)"]].drop_duplicates().shape[0] > 1)
        amount_gap = pd.notna(amount) and pd.notna(paid) and amount - paid > 1
        amount_unexplained = finance_status == "refund done" and pd.notna(amount) and pd.notna(paid) and pd.notna(deduction) and abs(amount - paid - deduction) > 1
        closed_unpaid = support_status == "closed" and finance_status != "refund done"
        if conflict:
            state = "DUPLICATE_OR_CONFLICT"
        elif a is None and b is None:
            state = "UNLOGGED_SHADOW_CASE"
        elif a is None:
            state = "FINANCE_ONLY"
        elif b is None:
            state = "SUPPORT_ONLY"
        elif closed_unpaid:
            state = "CLOSED_WITHOUT_PAYOUT"
        elif finance_status == "pending payout":
            state = "FINANCE_PENDING"
        elif amount_unexplained:
            state = "AMOUNT_REVIEW"
        elif len(open_esc):
            state = "ESCALATED"
        else:
            state = "MATCHED_SETTLED" if finance_status == "refund done" else "OTHER_REVIEW"
        start = request_date if pd.notna(request_date) else received_date
        if pd.isna(start) and len(er):
            start = er["Raised On_dt"].min()
        age = max(0, (SNAPSHOT - start).days) if pd.notna(start) else None
        pending_age = max(0, (SNAPSHOT - received_date).days) if finance_status == "pending payout" and pd.notna(received_date) else None
        components = {}
        if len(open_esc): components["OPEN_ESCALATION"] = 35
        if len(er) > 1: components["REPEAT_ESCALATION"] = 12
        if closed_unpaid: components["CLOSED_UNPAID"] = 30
        if a is not None and b is None: components["NO_FINANCE_HANDOFF"] = 25
        if finance_status == "pending payout" and pending_age is not None and pending_age >= 7: components["PENDING_7D"] = 20
        if age is not None and age >= 14 and finance_status != "refund done": components["OPEN_14D"] = 12
        if pd.notna(amount) and amount >= 50000: components["HIGH_AMOUNT_REVIEW"] = 8  # triage cue, not company policy
        if a is None and b is None: components["SHADOW_CASE"] = 30
        if conflict: components["CONFLICTING_ROWS"] = 20
        if amount_unexplained: components["AMOUNT_UNEXPLAINED"] = 18
        if finance_status == "refund done" and (pd.isna(processed_date) or pd.isna(paid)): components["INCOMPLETE_PAYOUT_EVIDENCE"] = 20
        score = sum(components.values())
        if a is None and b is None: team, action = "Support", "Create and validate canonical intake; locate original message before Finance handoff."
        elif a is not None and b is None: team, action = "Support", "Confirm handoff with Finance and obtain acknowledgement; correct Support status."
        elif finance_status == "pending payout": team, action = "Finance", "Review payout queue, assign a reviewer and send a verified status update."
        elif amount_unexplained: team, action = "Finance + Support", "Reconcile requested, paid and deduction amounts before replying."
        elif conflict: team, action = "Support + Finance", "Resolve duplicate/conflicting rows against source evidence."
        elif finance_status == "refund done": team, action = "Support", "Confirm agent notification and investigate any remaining complaint."
        else: team, action = "Support + Finance", "Validate eligibility and current lifecycle state."
        case = dict(id=ident, state=state, support_count=len(sr), finance_count=len(fr), escalation_count=len(er), open_escalations=len(open_esc), support_status=support_status, finance_status=finance_status, support_agent_normalized=support_agent, finance_agent_normalized=finance_agent, escalation_agent_normalized=escalation_agent, agent_normalized=support_agent or finance_agent or escalation_agent, support_route_normalized=support_route, finance_route_normalized=finance_route, escalation_route_normalized=escalation_route, route_normalized=support_route or finance_route or escalation_route, agent_disagreement=agent_disagreement, route_disagreement=route_disagreement, request_date=request_date, received_date=received_date, processed_date=processed_date, amount_requested=amount, amount_paid=paid, deduction=deduction, amount_gap=amount_gap, amount_unexplained=amount_unexplained, closed_unpaid=closed_unpaid, duplicate=duplicate, conflict=conflict, age_days=age, pending_age_days=pending_age, priority_score=score, priority="Critical" if score >= 70 else "High" if score >= 40 else "Medium" if score >= 20 else "Low", reason_codes=", ".join(components), score_components=components, evidence=f"Support rows {len(sr)} ({support_status or 'missing'}); Finance rows {len(fr)} ({finance_status or 'missing'}); escalation rows {len(er)} ({len(open_esc)} open)", human_review_required=bool(score or state!="MATCHED_SETTLED"), responsible_team=team, next_action=action, support_rows=sr.drop(columns=[c for c in sr if c.endswith('_dt')]).to_dict("records"), finance_rows=fr.drop(columns=[c for c in fr if c.endswith('_dt')]).to_dict("records"), escalation_rows=er.drop(columns=[c for c in er if c.endswith('_dt')]).to_dict("records"))
        case["safe_reply"] = safe_reply(case)
        cases.append(case)
    c = pd.DataFrame(cases)
    monthly = pd.DataFrame({"month": pd.period_range("2026-02", "2026-06", freq="M").astype(str)})
    for name, frame, datecol in [("requests",s.drop_duplicates("id"),"Request Date_dt"),("finance_received",f.drop_duplicates("id"),"Received On_dt"),("payouts_done",f[f["Payout Status"].map(norm_text)=="refund done"].drop_duplicates("id"),"Processed On_dt"),("escalations",e,"Raised On_dt")]:
        monthly[name] = monthly.month.map(frame.groupby(frame[datecol].dt.to_period("M").astype(str)).size()).fillna(0).astype(int)
    monthly["escalations_per_100"] = (monthly.escalations / monthly.requests * 100).round(1)
    summary = {
        "support_rows":len(s), "finance_rows":len(f), "escalation_rows":len(e), "canonical_cases":len(c),
        "matched":int(((c.support_count>0)&(c.finance_count>0)).sum()), "support_only":int(((c.support_count>0)&(c.finance_count==0)).sum()), "finance_only":int(((c.support_count==0)&(c.finance_count>0)).sum()), "shadow_cases":int(((c.support_count==0)&(c.finance_count==0)).sum()),
        "closed_without_completed_payout":int(c.closed_unpaid.sum()), "closed_pending_overlap":int((c.closed_unpaid & (c.finance_status=="pending payout")).sum()), "pending_payout":int((c.finance_status=="pending payout").sum()), "open_escalations":int((e.Status.map(norm_text)=="open").sum()),
        "duplicate_support_ids":int((s.groupby("id").size()>1).sum()), "duplicate_finance_ids":int((f.groupby("id").size()>1).sum()), "exact_duplicate_support_rows":int(raw["Support_Tracker"].duplicated().sum()), "exact_duplicate_finance_rows":int(raw["Finance_Tracker"].duplicated().sum()),
        "malformed_support_ids":int(s.id.isna().sum()), "malformed_finance_ids":int(f.id.isna().sum()), "malformed_escalation_ids":int(e.id.isna().sum()),
        "agent_disagreements":int(c.agent_disagreement.sum()), "route_disagreements":int(c.route_disagreement.sum()),
        "completed_amount_gaps":int(((c.finance_status=="refund done")&c.amount_gap).sum()), "unexplained_completed_gaps":int(c.amount_unexplained.sum()),
    }
    matched = c[(c.support_count>0)&(c.finance_count>0)]
    handoff = (matched.received_date-matched.request_date).dt.days.dropna()
    end = (matched[matched.finance_status=="refund done"].processed_date-matched[matched.finance_status=="refund done"].request_date).dt.days.dropna()
    summary.update(handoff_mean_days=round(handoff.mean(),2), handoff_n=len(handoff), payout_mean_days=round(end.mean(),2), payout_n=len(end), pending_age_median_days=float(c.pending_age_days.dropna().median()), open_escalation_age_median_days=float((SNAPSHOT-e.loc[e.Status.map(norm_text)=="open","Raised On_dt"]).dt.days.median()))
    return c, monthly, summary, raw


@lru_cache(maxsize=1)
def _known_agents():
    return tuple(sorted(pd.read_excel(WORKBOOK, sheet_name="Support_Tracker")["Agent"].dropna().astype(str).str.strip().unique(), key=len, reverse=True))


def parse_intake(message, sender="", channel="WhatsApp"):
    text = message.strip()
    agent = sender.strip() or next((name for name in _known_agents() if name.casefold() in text.casefold()), "")
    route = re.search(r"\b([A-Z]{3})\s*[-/]\s*([A-Z]{3})\b", text, re.I)
    ref = re.search(r"\bRF\s*[- ]?\s*\d+\b", text, re.I)
    date = re.search(r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|last week|pichle hafte|2 hafte|two weeks)\b", text, re.I)
    ident = norm_id(ref.group()) if ref else None
    proposed = ident or "INTAKE-" + hashlib.sha256((agent+"|"+text).encode()).hexdigest()[:8].upper()
    issue = "amount dispute" if re.search(r"deduction|short payment|kam amount|less than",text,re.I) else "status follow-up" if re.search(r"kya hua|status|update|waiting|kab|not received|nahi mila|hafte",text,re.I) else "refund request / unclear"
    missing = [field for field, value in [("agent",agent),("route",route),("reference",ident),("request date",date)] if not value]
    if date and not re.match(r"\d",date.group()):missing.append("request date is relative/unverified")
    return {"proposed_id":proposed,"agent":agent or None,"route":norm_route(route.group()) if route else None,"reference":ident,"date_phrase":date.group() if date else None,"issue":issue,"channel":channel,"missing_or_uncertain":missing,"manual_review":bool(missing) or issue=="amount dispute","acknowledgement":f"We received your refund message{f' about {ident}' if ident else ''}. We are checking the details and will share a verified update. No payout date is confirmed.","raw_message":text}


def copilot(question, cases, monthly):
    q = question.lower()
    match = re.search(r"rf\s*[- ]?\s*\d+", q, re.I)
    if match:
        ident = norm_id(match.group())
        found = cases[cases.id==ident]
        if found.empty: return f"No record for {ident} in this snapshot. I cannot infer its payout status."
        c = found.iloc[0]
        if "draft" in q or "update" in q: return f"{ident}: {c.safe_reply}"
        return f"{ident}: {c.state}; priority {c.priority} ({c.priority_score} points). Reasons: {c.reason_codes or 'none'}. Evidence: Support rows {c.support_count}, Finance rows {c.finance_count}, open escalations {c.open_escalations}. Next: {c.next_action}"
    if "closed" in q and ("payout" in q or "finance" in q):
        x = cases[cases.closed_unpaid].sort_values("priority_score",ascending=False)
        return f"{len(x)} Support-closed cases lack a completed Finance payout. Highest priority: {', '.join(x.id.head(15))}. Filter the workbench to see all."
    if "oldest" in q and "pending" in q:
        x = cases[cases.finance_status=="pending payout"].sort_values("pending_age_days",ascending=False).head(10)
        return "Oldest pending payouts at 30 June 2026: " + ", ".join(f"{r.id} ({int(r.pending_age_days)}d)" for r in x.itertuples())
    if "june" in q and ("backlog" in q or "summary" in q):
        r = monthly[monthly.month=="2026-06"].iloc[0]
        n = int((cases.finance_status=="pending payout").sum())
        return f"June: {r.requests} Support request rows, {r.payouts_done} completed payout rows, {r.escalations} escalation rows ({r.escalations_per_100} per 100 request rows). {n} cases were marked Pending Payout at the 30 June snapshot. Counts are from separate trackers and do not establish causality."
    return "I can answer about a specific RF ticket, closed Support cases without completed payout, oldest pending payouts, or the June backlog. The snapshot cannot answer questions about live status or policy."
