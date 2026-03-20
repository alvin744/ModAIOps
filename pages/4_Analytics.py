import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_cases

st.set_page_config(page_title="Analytics", page_icon="📊", layout="wide")

st.title("📊 Analytics")
st.caption("Monitor moderation outcomes, queue health, and workflow performance.")

df = load_cases().copy()

st.sidebar.header("Filters")
selected_category = st.sidebar.selectbox(
    "Violation Category",
    options=["All"] + sorted(df["violation_category"].dropna().unique().tolist())
)
selected_status = st.sidebar.selectbox(
    "Status",
    options=["All"] + sorted(df["status"].dropna().unique().tolist())
)

filtered_df = df.copy()
if selected_category != "All":
    filtered_df = filtered_df[filtered_df["violation_category"] == selected_category]
if selected_status != "All":
    filtered_df = filtered_df[filtered_df["status"] == selected_status]

col1, col2, col3, col4 = st.columns(4)

avg_review_time = round(filtered_df[filtered_df["review_time_mins"] > 0]["review_time_mins"].mean(), 1) if not filtered_df[filtered_df["review_time_mins"] > 0].empty else 0
escalation_rate = (
    (filtered_df["status"] == "Escalated").sum() / len(filtered_df) if len(filtered_df) > 0 else 0
)
backlog = filtered_df["status"].isin(["Pending", "In Review"]).sum()

reviewed = filtered_df[filtered_df["final_decision"].notna() & (filtered_df["final_decision"] != "")]
agreement_rate = (
    (reviewed["ai_recommendation"] == reviewed["final_decision"]).mean()
    if not reviewed.empty else 0
)

col1.metric("Avg Review Time", f"{avg_review_time} mins")
col2.metric("Escalation Rate", f"{escalation_rate:.1%}")
col3.metric("Pending Backlog", int(backlog))
col4.metric("AI / Human Agreement", f"{agreement_rate:.1%}")

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Outcome Distribution")
    outcome_counts = (
        filtered_df["final_decision"]
        .fillna("No Decision")
        .replace("", "No Decision")
        .value_counts()
        .reset_index()
    )
    outcome_counts.columns = ["final_decision", "count"]
    fig_outcome = px.bar(
        outcome_counts,
        x="final_decision",
        y="count",
        title="Final Decisions"
    )
    st.plotly_chart(fig_outcome, use_container_width=True)

with right:
    st.subheader("Cases by Violation Category")
    category_counts = (
        filtered_df["violation_category"]
        .value_counts()
        .reset_index()
    )
    category_counts.columns = ["violation_category", "count"]
    fig_category = px.pie(
        category_counts,
        names="violation_category",
        values="count",
        title="Category Mix"
    )
    st.plotly_chart(fig_category, use_container_width=True)

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Backlog by Priority")
    backlog_df = filtered_df[filtered_df["status"].isin(["Pending", "In Review"])]
    if not backlog_df.empty:
        priority_counts = backlog_df["priority"].value_counts().reset_index()
        priority_counts.columns = ["priority", "count"]
        fig_backlog = px.bar(
            priority_counts,
            x="priority",
            y="count",
            title="Pending Cases by Priority"
        )
        st.plotly_chart(fig_backlog, use_container_width=True)
    else:
        st.info("No backlog cases for current filters.")

with right:
    st.subheader("Review Time by Category")
    review_time_df = filtered_df[filtered_df["review_time_mins"] > 0]
    if not review_time_df.empty:
        avg_time_by_category = (
            review_time_df.groupby("violation_category", as_index=False)["review_time_mins"]
            .mean()
            .sort_values("review_time_mins", ascending=False)
        )
        fig_review_time = px.bar(
            avg_time_by_category,
            x="violation_category",
            y="review_time_mins",
            title="Average Review Time"
        )
        st.plotly_chart(fig_review_time, use_container_width=True)
    else:
        st.info("No reviewed cases with timing data.")

st.divider()

st.subheader("Filtered Case Data")
st.dataframe(filtered_df, use_container_width=True, hide_index=True)