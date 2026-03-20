import streamlit as st
from utils.data_loader import load_cases

st.set_page_config(page_title="Review Queue", page_icon="📋", layout="wide")

st.title("📋 Review Queue")

df = load_cases()

with st.sidebar:
    st.header("Filters")
    categories = st.multiselect(
        "Violation Category",
        options=sorted(df["violation_category"].dropna().unique()),
        default=[],
    )
    priorities = st.multiselect(
        "Priority",
        options=sorted(df["priority"].dropna().unique()),
        default=[],
    )
    statuses = st.multiselect(
        "Status",
        options=sorted(df["status"].dropna().unique()),
        default=[],
    )
    regions = st.multiselect(
        "Region",
        options=sorted(df["region"].dropna().unique()),
        default=[],
    )
    content_types = st.multiselect(
        "Content Type",
        options=sorted(df["content_type"].dropna().unique()),
        default=[],
    )

filtered_df = df.copy()

if categories:
    filtered_df = filtered_df[filtered_df["violation_category"].isin(categories)]
if priorities:
    filtered_df = filtered_df[filtered_df["priority"].isin(priorities)]
if statuses:
    filtered_df = filtered_df[filtered_df["status"].isin(statuses)]
if regions:
    filtered_df = filtered_df[filtered_df["region"].isin(regions)]
if content_types:
    filtered_df = filtered_df[filtered_df["content_type"].isin(content_types)]

filtered_df = filtered_df.sort_values(
    by=["risk_score", "created_at"],
    ascending=[False, False],
)

st.write(f"Showing **{len(filtered_df)}** cases")

display_cols = [
    "case_id",
    "case_type",
    "content_type",
    "region",
    "language",
    "violation_category",
    "risk_score",
    "model_confidence",
    "ai_recommendation",
    "status",
    "priority",
    "assigned_reviewer",
    "created_at",
]

st.dataframe(
    filtered_df[display_cols],
    use_container_width=True,
    hide_index=True,
)