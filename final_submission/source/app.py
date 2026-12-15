"""Run: streamlit run app.py"""
import pandas as pd
import streamlit as st
from ops import analyze, copilot, parse_intake, SNAPSHOT

st.set_page_config(page_title="Refund Operations Control Tower", page_icon="🧭", layout="wide")
st.markdown("""<style>.block-container{max-width:1450px;padding-top:4rem}h1,h2,h3{color:#17334a}div[data-testid="stMetric"]{background:#f1f6f8;border:1px solid #d7e4e9;border-radius:12px;padding:14px}.eyebrow{color:#386c80;font-size:.8rem;letter-spacing:.12em;text-transform:uppercase;font-weight:700}.note{background:#edf6f5;border-left:4px solid #268d87;padding:12px}</style>""",unsafe_allow_html=True)

@st.cache_data
def data(): return analyze()

cases, monthly, summary, raw = data()
st.markdown('<div class="eyebrow">BharatTrip · synthetic assessment data · 30 June 2026 snapshot</div>',unsafe_allow_html=True)
st.title("Refund Operations Control Tower")
st.caption("Read-only triage of the supplied anonymised workbook. No payouts or agent messages are sent.")
views=["Executive Overview","Reconciliation Workbench","Action Queue","Case Investigation","Omnichannel Intake","Operations Copilot","Data Quality & Operating Model"]
view=st.sidebar.radio("Navigate",views)
st.sidebar.info("Observed = source evidence. Calculated = reproducible analysis. Proposed = workflow or pilot design.")
st.sidebar.caption(f"Snapshot: {SNAPSHOT.date()}")

def queue_frame(df):
    return df[["id","priority","priority_score","state","reason_codes","score_components","evidence","age_days","pending_age_days","open_escalations","responsible_team","next_action","safe_reply","human_review_required"]].rename(columns={"id":"Ticket","priority":"Priority","priority_score":"Score","state":"State","reason_codes":"Reason codes","score_components":"Score components","evidence":"Evidence","age_days":"Age days","pending_age_days":"Pending days","open_escalations":"Open escalations","responsible_team":"Owner","next_action":"Next action","safe_reply":"Safe agent draft","human_review_required":"Human review required"})

def filters(df):
    a,b,c=st.columns([2,2,2]); search=a.text_input("Find ticket",placeholder="RF-1098"); states=b.multiselect("State",sorted(df.state.unique())); levels=c.multiselect("Priority",["Critical","High","Medium","Low"])
    if search:df=df[df.id.str.contains(search.strip(),case=False,regex=False)]
    if states:df=df[df.state.isin(states)]
    if levels:df=df[df.priority.isin(levels)]
    return df

if view==views[0]:
    st.subheader("Observed workload and exceptions")
    for col,label,key in zip(st.columns(6),["Canonical cases","Pending payout","Support only","Finance only","Closed, unpaid","Open escalations"],["canonical_cases","pending_payout","support_only","finance_only","closed_without_completed_payout","open_escalations"]):col.metric(label,summary[key])
    st.caption(f"Canonical cases include escalation-only references. Of {summary['closed_without_completed_payout']} Support-closed/unpaid cases, {summary['closed_pending_overlap']} are also Pending Payout; tiles are not additive.")
    a,b=st.columns(2)
    with a:st.markdown("**Escalations per 100 Support requests**");st.line_chart(monthly.set_index("month")["escalations_per_100"])
    with b:st.markdown("**Intake vs completed payout events**");st.line_chart(monthly.set_index("month")[["requests","payouts_done"]])
    st.dataframe(monthly,hide_index=True,use_container_width=True)
    st.caption("February escalation logging had not started. Payouts are grouped by processed month; requests by request month. This is not a cohort conversion rate.")
    pending=cases[cases.finance_status=="pending payout"].pending_age_days.dropna()
    st.markdown("**Pending payout ageing at snapshot**")
    st.bar_chart(pd.cut(pending,bins=[-1,2,6,13,9999],labels=["0–2 days","3–6 days","7–13 days","14+ days"]).value_counts().sort_index())
    st.markdown('<div class="note"><b>Hypothesis:</b> Flat intake alongside more escalations and pending payouts points to lifecycle visibility and handoff problems. The extract cannot prove causes of individual delays.</div>',unsafe_allow_html=True)

elif view in (views[1],views[2]):
    st.subheader(view)
    st.caption("One row per normalized RF reference. Every score component is inspectable. Thresholds are triage assumptions, not payout policy.")
    df=cases if view==views[1] else cases[(cases.priority_score>0)|(cases.state!="MATCHED_SETTLED")]
    df=filters(df).sort_values(["priority_score","id"],ascending=[False,True]); out=queue_frame(df)
    st.dataframe(out,hide_index=True,use_container_width=True,height=550)
    st.download_button("Export current action queue CSV",out.to_csv(index=False).encode(),"refund_action_queue.csv","text/csv")
    if view==views[1]:st.download_button("Export full reconciliation CSV",queue_frame(cases).to_csv(index=False).encode(),"refund_reconciliation.csv","text/csv")
    if view==views[2] and len(df):
        selected=st.selectbox("Inspect score",df.id.tolist()); item=df[df.id==selected].iloc[0]
        st.json(item.score_components)
        st.write(f"Evidence: {item.support_count} Support row(s), {item.finance_count} Finance row(s), {item.escalation_count} escalation row(s). Support: {item.support_status or 'missing'}; Finance: {item.finance_status or 'missing'}.")
        st.write("Human review is required before changing money, policy status or an agent-facing amount.")

elif view==views[3]:
    st.subheader("Case Investigation")
    ident=st.selectbox("Ticket",cases.id.tolist(),index=cases.id.tolist().index("RF-1098")); item=cases[cases.id==ident].iloc[0]
    a,b,c=st.columns(3);a.markdown(f"**State**  \n`{item.state}`");b.metric("Priority",f"{item.priority} · {item.priority_score}");c.metric("Open escalations",item.open_escalations)
    st.write("**Why flagged:**",item.reason_codes or "No score components")
    st.write("**Normalized agent / route:**",item.agent_normalized or "unknown","/",item.route_normalized or "unknown")
    st.write("**Likely failure mode (inferred):**",item.state.replace("_"," ").lower())
    st.write("**Next step:**",item.next_action)
    st.write("**Safe agent draft:**",item.safe_reply)
    events=[]
    for date,name in [(item.request_date,"Support request"),(item.received_date,"Finance received"),(item.processed_date,"Finance processed")]:
        if pd.notna(date):events.append({"date":str(date.date()),"event":name})
    for row in item.escalation_rows:
        date=pd.to_datetime(row.get("Raised On"),errors="coerce")
        if pd.notna(date):events.append({"date":str(date.date()),"event":f"Escalation {row.get('Escalation ID')} raised"})
    st.markdown("#### Lifecycle timeline · observed")
    st.dataframe(pd.DataFrame(events).sort_values("date") if events else pd.DataFrame(columns=["date","event"]),hide_index=True,use_container_width=True)
    if item.closed_unpaid:st.error("Support says Closed; Finance has no completed payout evidence.")
    if item.conflict:st.warning("Duplicate rows disagree. Resolve against original transaction before quoting an amount.")
    if item.agent_disagreement or item.route_disagreement:st.warning("Agent or route differs between trackers after normalization. Check the raw rows before linking or communicating.")
    x,y,z=st.tabs(["Support raw rows","Finance raw rows","Escalation raw rows"])
    with x:st.dataframe(pd.DataFrame(item.support_rows),use_container_width=True)
    with y:st.dataframe(pd.DataFrame(item.finance_rows),use_container_width=True)
    with z:st.dataframe(pd.DataFrame(item.escalation_rows),use_container_width=True)

elif view==views[4]:
    st.subheader("Omnichannel Intake Demonstration")
    examples={"RF-1098 · Nomad WhatsApp":("Nomad Travel","WhatsApp","Bhai refund ka kya hua? BLR-MAA wala. 2 hafte ho gaye, koi jawab nahi."),"RF-1099 · Peak email":("Peak Journeys","Email","I cancelled booking for DEL-DXB last week. I have not received anything and have no reference number. Please help.")}
    example=st.selectbox("Example",["Custom message",*examples]);default=examples.get(example,("","WhatsApp",""))
    sender=st.text_input("Agent / sender (if known)",default[0]);channel=st.selectbox("Channel",["WhatsApp","Email","Phone","Portal"],index=["WhatsApp","Email","Phone","Portal"].index(default[1]));msg=st.text_area("Incoming message",default[2],height=130)
    if msg.strip():st.json(parse_intake(msg,sender,channel));st.info("Proposed ID is a local key until validated and saved. The demo sends nothing.")
    st.caption("Rules validate critical fields; classification helps triage. Missing or disputed details route to a person.")

elif view==views[5]:
    st.subheader("Grounded Operations Copilot")
    st.caption("Local query templates use only this reconciled snapshot. No API key is needed.")
    q=st.text_input("Ask",placeholder="Why is RF-1098 at risk?")
    if q:st.info(copilot(q,cases,monthly))
    st.write("Try: `Which closed Support tickets have no completed payout?` · `What are the oldest pending payouts?` · `Summarize the June backlog` · `Draft an update for RF-1099`")

else:
    st.subheader("Data Quality & Auditability")
    st.json(summary)
    st.write("**Normalization log:** RF spacing and '(revised)' suffix normalized; text trimmed and case-folded; routes uppercased; mixed dates parsed day-first. Raw values remain visible in Case Investigation.")
    st.write("**Duplicate/conflict report**")
    st.dataframe(cases[cases.duplicate][["id","support_count","finance_count","conflict","state"]],hide_index=True,use_container_width=True)
    st.write("**Metric definitions:** Canonical = union of valid RF IDs across three sheets. Closed-unpaid = Support Closed without Finance Refund Done. Pending age = 30 June minus Finance received date. Escalations per 100 = monthly escalation rows / unique Support IDs requested in month × 100; an event ratio, not share of cases escalated.")
    st.write("**Limits:** 19 escalation rows have no linkable RF. The workbook has no payout reference, authorization policy, SLA or message delivery log. February escalation logging was absent. Conflicting amounts cannot be resolved from this extract.")
    st.subheader("Proposed operating model · requires approval")
    st.code("INTAKE_CAPTURED → VALIDATED → FINANCE_RECEIVED → PAYOUT_REVIEW → PAYOUT_INITIATED → SETTLED / REJECTED → AGENT_NOTIFIED")
    st.write("Support owns intake, agent identity, route, source message and acknowledgement. Finance owns eligibility, deductions, approval, payout reference and settlement evidence. Every handoff needs an owner and acknowledgement timestamp. A daily queue surfaces missing handoffs, stale pending cases, conflicting amounts and complaints. Draft status updates only from verified states. Disputes, policy exceptions and money movement require human authorization and an audit trail.")
    st.write("**Pilot assumptions:** 1 business day for handoff acknowledgement; 2 business days for a verified status update; overdue cases route to a team lead and backup owner. Finance/Risk must approve these before rollout. No payment threshold is established in the data.")
