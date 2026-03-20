import streamlit as st
from utils.data_loader import load_cases

st.set_page_config(page_title="ModOps AI", page_icon="🛡️", layout="wide")

st.title("ModOps AI")
st.caption("AI-powered Moderation, Safety & Operations Platform")

cases_df = load_cases()
pending_count = int(cases_df["status"].isin(["Pending", "In Review"]).sum())
critical_count = int((cases_df["priority"] == "Critical").sum())
high_risk_count = int((cases_df["risk_score"] >= 80).sum())

col1, col2, col3 = st.columns(3)
col1.metric("Open Backlog", pending_count)
col2.metric("Critical Cases", critical_count)
col3.metric("High-Risk Cases", high_risk_count)

st.markdown("### What this demo shows")
st.markdown(
    """
- **Operations Overview**: queue health, reviewer allocation, SLA risk, and staffing recommendations  
- **Risk-Priority Queue**: dynamic filtering for high-risk moderation work  
- **Human Review Console**: reviewer decisioning with audit logging  
- **Risk Threshold Tuning**: threshold tradeoff simulation  
- **Ops Performance Dashboard**: backlog, outcomes, and review efficiency  
- **Policy Impact Analysis**: compare current vs proposed enforcement policies  
"""
)

st.info(
    "Start with **Operations Overview** to understand queue health, SLA risk, and workforce allocation."
)
