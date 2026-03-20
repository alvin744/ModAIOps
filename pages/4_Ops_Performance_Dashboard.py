import streamlit as st
import plotly.express as px
from utils.data_loader import load_cases

st.set_page_config(page_title="Ops Performance Dashboard", page_icon="📊", layout="wide")

st.title("📊 Ops Performance Dashboard")
st.caption("Monitor moderation outcomes, queue health, backlog, and workflow performance.")

df = load_cases().copy()

st.sidebar.header("Filters")
selected_category = st.sidebar.selectbox("Violation Category", ["All"] + sorted(df["violation_category"].dropna().unique().tolist()))
selected_status = st.sidebar.selectbox("Status", ["All"] + sorted(df["status"].dropna().unique().tolist()))

filtered_df = df.copy()
if selected_category != "All":
    filtered_df = filtered_df[filtered_df["violation_category"] == selected_category]
if selected_status != "All":
    filtered_df = filtered_df[filtered_df["status"] == selected_status]

avg_review_time = round(filtered_df[filtered_df["review_time_mins"] > 0]["review_time_mins"].mean(), 1) if not filtered_df[filtered_df["review_time_mins"] > 0].empty else 0
escalation_rate = (filtered_df["status"] == "Escalated").sum() / len(filtered_df) if len(filtered_df) > 0 else 0
backlog = int(filtered_df["status"].isin(["Pending", "In Review"]).sum())
reviewed = filtered_df[filtered_df["final_decision"].notna() & (filtered_df["final_decision"] != "")]
agreement_rate = (reviewed["ai_recommendation"] == reviewed["final_decision"]).mean() if not reviewed.empty else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Avg Review Time", f"{avg_review_time} mins")
col2.metric("Escalation Rate", f"{escalation_rate:.1%}")
col3.metric("Pending Backlog", backlog)
col4.metric("AI / Human Agreement", f"{agreement_rate:.1%}")

left, right = st.columns(2)
with left:
    outcome_counts = filtered_df["final_decision"].fillna("No Decision").replace("", "No Decision").value_counts().reset_index()
    outcome_counts.columns = ["final_decision", "count"]
    st.plotly_chart(px.bar(outcome_counts, x="final_decision", y="count", title="Final Decisions"), use_container_width=True)
with right:
    category_counts = filtered_df["violation_category"].value_counts().reset_index()
    category_counts.columns = ["violation_category", "count"]
    st.plotly_chart(px.pie(category_counts, names="violation_category", values="count", title="Category Mix"), use_container_width=True)

backlog_df = filtered_df[filtered_df["status"].isin(["Pending", "In Review"])]
left, right = st.columns(2)
with left:
    if not backlog_df.empty:
        priority_counts = backlog_df["priority"].value_counts().reset_index()
        priority_counts.columns = ["priority", "count"]
        st.plotly_chart(px.bar(priority_counts, x="priority", y="count", title="Pending Cases by Priority"), use_container_width=True)
    else:
        st.info("No backlog cases for current filters.")
with right:
    review_time_df = filtered_df[filtered_df["review_time_mins"] > 0]
    if not review_time_df.empty:
        avg_time_by_category = review_time_df.groupby("violation_category", as_index=False)["review_time_mins"].mean().sort_values("review_time_mins", ascending=False)
        st.plotly_chart(px.bar(avg_time_by_category, x="violation_category", y="review_time_mins", title="Average Review Time"), use_container_width=True)
    else:
        st.info("No reviewed cases with timing data.")

st.subheader("Filtered Case Data")
st.dataframe(filtered_df, use_container_width=True, hide_index=True)
