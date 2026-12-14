import pandas as pd
from ops import SHEETS, analyze, load, norm_id, norm_route, norm_text, parse_date, parse_intake, safe_reply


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
    assert cases.set_index("id").loc["RF-1098","agent_normalized"]=="nomad travel"
    assert cases.set_index("id").loc["RF-1098","route_normalized"]=="BLR-MAA"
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


def test_reconciliation_handles_conflict_and_shadow_fixture(tmp_path):
    path=tmp_path/"fixture.xlsx"
    support=pd.DataFrame([
        {"Ticket ID":" RF 1 ","Status":"Closed ","Refund Amount (INR)":1000,"Request Date":"01-06-2026"},
        {"Ticket ID":"RF-0001","Status":"Closed","Refund Amount (INR)":900,"Request Date":"01-06-2026"},
        {"Ticket ID":"RF-0002","Status":"Closed","Refund Amount (INR)":500,"Request Date":"bad date"},
    ]).reindex(columns=SHEETS["Support_Tracker"])
    finance=pd.DataFrame([{"Ref No":"RF-0001 (revised)","Payout Status":"Pending Payout","Received On":"03-06-2026"}]).reindex(columns=SHEETS["Finance_Tracker"])
    escalations=pd.DataFrame([{"Related Ticket / Ref":"RF-0003","Status":"Open","Raised On":"04-06-2026"}]).reindex(columns=SHEETS["Escalations"])
    with pd.ExcelWriter(path) as writer:
        pd.DataFrame({"note":["fixture"]}).to_excel(writer,sheet_name="Read_Me",index=False)
        support.to_excel(writer,sheet_name="Support_Tracker",index=False)
        finance.to_excel(writer,sheet_name="Finance_Tracker",index=False)
        escalations.to_excel(writer,sheet_name="Escalations",index=False)
    cases,_,summary,_=analyze(path)
    assert summary["canonical_cases"]==3
    assert summary["closed_without_completed_payout"]==2
    assert cases.set_index("id").loc["RF-0001","state"]=="DUPLICATE_OR_CONFLICT"
    assert cases.set_index("id").loc["RF-0002","state"]=="SUPPORT_ONLY"
    assert cases.set_index("id").loc["RF-0003","state"]=="UNLOGGED_SHADOW_CASE"
    assert "CONFLICTING_ROWS" in cases.set_index("id").loc["RF-0001","score_components"]
