import streamlit as st
import pandas as pd
from utils.data_loader import load_cases
from utils.metrics import (
    get_total_cases,
    get_pending_cases,
    get_high_risk_cases,
    get_escalated_cases,
    get_avg_review_time,
    get_false_positive_rate,
    get_top_categories,
)

st.set_page_config(
    page_title="GuardianOps",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ GuardianOps")
st.caption("AI-assisted safety review and enforcement console")

df = load_cases()

col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    st.metric("Total Flagged Cases", get_total_cases(df))
with col2:
    st.metric("Pending Review", get_pending_cases(df))
with col3:
    st.metric("High-Risk Cases", get_high_risk_cases(df))
with col4:
    st.metric("Escalated Cases", get_escalated_cases(df))
with col5:
    st.metric("Avg Review Time (mins)", get_avg_review_time(df))
with col6:
    st.metric("False Positive Rate", f"{get_false_positive_rate(df):.1f}%")

st.divider()

left, right = st.columns([2, 1])

with left:
    st.subheader("Top Violation Categories")
    top_categories = get_top_categories(df)
    st.bar_chart(top_categories.set_index("violation_category"))

with right:
    st.subheader("Quick Summary")
    st.write(f"- Total pending cases: **{get_pending_cases(df)}**")
    st.write(f"- Critical / high-risk cases: **{get_high_risk_cases(df)}**")
    st.write(f"- Escalated cases: **{get_escalated_cases(df)}**")
    st.write("- Review queue and case details are available from the left sidebar.")

st.divider()

st.subheader("Recent Cases")
recent_cases = df.sort_values("created_at", ascending=False).head(10)[
    [
        "case_id",
        "case_type",
        "content_type",
        "violation_category",
        "risk_score",
        "ai_recommendation",
        "status",
        "priority",
        "assigned_reviewer",
    ]
]
st.dataframe(recent_cases, use_container_width=True, hide_index=True)