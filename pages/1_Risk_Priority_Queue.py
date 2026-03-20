import streamlit as st
from utils.data_loader import load_cases
from utils.helpers import get_queue_name, get_priority_rank

st.set_page_config(page_title="Risk-Priority Queue", page_icon="📋", layout="wide")

st.title("📋 Risk-Priority Queue")
st.caption("Prioritize high-risk moderation work by category, queue, geography, and status.")

df = load_cases().copy()
df["queue_name"] = df["violation_category"].apply(get_queue_name)
df["priority_rank"] = df["priority"].apply(get_priority_rank)

with st.sidebar:
    st.header("Filters")
    categories = st.multiselect("Violation Category", options=sorted(df["violation_category"].dropna().unique()), default=[])
    priorities = st.multiselect("Priority", options=sorted(df["priority"].dropna().unique()), default=[])
    statuses = st.multiselect("Status", options=sorted(df["status"].dropna().unique()), default=[])
    queues = st.multiselect("Queue", options=sorted(df["queue_name"].dropna().unique()), default=[])
    regions = st.multiselect("Region", options=sorted(df["region"].dropna().unique()), default=[])
    min_risk = st.slider("Minimum Risk Score", 0, 100, 70)

filtered_df = df.copy()
if categories:
    filtered_df = filtered_df[filtered_df["violation_category"].isin(categories)]
if priorities:
    filtered_df = filtered_df[filtered_df["priority"].isin(priorities)]
if statuses:
    filtered_df = filtered_df[filtered_df["status"].isin(statuses)]
if queues:
    filtered_df = filtered_df[filtered_df["queue_name"].isin(queues)]
if regions:
    filtered_df = filtered_df[filtered_df["region"].isin(regions)]
filtered_df = filtered_df[filtered_df["risk_score"] >= min_risk]
filtered_df = filtered_df.sort_values(by=["priority_rank", "risk_score", "created_at"], ascending=[False, False, True])

st.write(f"Showing **{len(filtered_df)}** cases")

st.dataframe(
    filtered_df[
        [
            "case_id",
            "content_type",
            "region",
            "violation_category",
            "queue_name",
            "risk_score",
            "model_confidence",
            "ai_recommendation",
            "status",
            "priority",
            "assigned_reviewer",
            "created_at",
        ]
    ],
    use_container_width=True,
    hide_index=True,
)
