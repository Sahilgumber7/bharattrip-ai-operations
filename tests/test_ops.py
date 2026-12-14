import pandas as pd
from ops import analyze, load, norm_id, norm_route, norm_text, parse_date, parse_intake, safe_reply


def test_normalization_and_malformed():
    assert norm_id(" rf 1079 ") == "RF-1079"
    assert norm_id("RF-1313 (revised)") == "RF-1313"
    assert norm_id("no ref") is None
    assert norm_id(None) is None
    assert norm_route(" del / dxb ") == "DEL-DXB"
    assert norm_text(" Closed  ") == "closed"
    assert pd.isna(parse_date("not a date"))
    assert parse_date("09-06-2026") == pd.Timestamp("2026-06-09")


def test_workbook_contract_and_reconciliation():
    raw=load()
    assert set(raw)=={"Support_Tracker","Finance_Tracker","Escalations"}
    cases,monthly,s,_=analyze()
    assert (s["support_rows"],s["finance_rows"],s["escalation_rows"])==(755,689,155)
    assert s["matched"]+s["support_only"]+s["finance_only"]+s["shadow_cases"]==s["canonical_cases"]
    assert s["matched"]==664 and s["support_only"]==69 and s["finance_only"]==16
    assert s["duplicate_support_ids"]==22 and s["exact_duplicate_support_rows"]==12
    assert s["malformed_escalation_ids"]==19
    assert set(cases[cases.state=="UNLOGGED_SHADOW_CASE"].id)>={"RF-1098","RF-1099"}
    assert set(cases[cases.conflict].id)>={"RF-1041","RF-1368","RF-1435"}
    assert int(monthly[monthly.month=="2026-06"].escalations.iloc[0])==75


def test_priority_and_safe_draft():
    cases,_,_,_=analyze()
    shadow=cases[cases.id=="RF-1098"].iloc[0]
    assert shadow.priority_score==sum(shadow.score_components.values())
    assert "OPEN_ESCALATION" in shadow.score_components
    assert "SHADOW_CASE" in shadow.score_components
    assert "No payout date is confirmed" in shadow.safe_reply
    assert "paid" not in shadow.safe_reply.lower()
    pending=cases[cases.finance_status=="pending payout"].iloc[0]
    assert "No payout date is confirmed" in pending.safe_reply
    assert "processed on" not in pending.safe_reply


def test_intake_does_not_invent_reference_or_amount():
    result=parse_intake("Bhai refund ka kya hua? BLR-MAA wala. 2 hafte ho gaye", "Nomad Travel")
    assert result["route"]=="BLR-MAA"
    assert result["reference"] is None
    assert result["manual_review"]
    assert "reference" in result["missing_or_uncertain"]
    assert "payout date" in result["acknowledgement"]
    inferred=parse_intake("Peak Journeys cancelled DEL-DXB last week; any refund update?", "")
    assert inferred["agent"]=="Peak Journeys"
    assert "request date is relative/unverified" in inferred["missing_or_uncertain"]
