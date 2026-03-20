import streamlit as st
import pandas as pd
from utils.data_loader import load_cases, load_reviewers

st.set_page_config(page_title="Operations Overview", page_icon="📈", layout="wide")


def map_queue(violation_category: str) -> str:
    if pd.isna(violation_category):
        return "General Review"

    category = str(violation_category).strip().lower()

    if category in ["fraud", "scam", "transaction fraud"]:
        return "Fraud"
    if category in ["child safety", "teen safety", "youth safety", "minor safety"]:
        return "Youth Safety"
    if category in ["violence", "terrorism", "sexual exploitation", "severe harm"]:
        return "High Risk"

    return "General Review"


def normalize_priority(priority: str) -> str:
    if pd.isna(priority):
        return "Medium"

    value = str(priority).strip().lower()
    priority_map = {
        "critical": "Critical",
        "high": "High",
        "medium": "Medium",
        "low": "Low",
        "besar": "High",
    }
    return priority_map.get(value, str(priority).title())


def build_queue_health(cases_df: pd.DataFrame, reviewers_df: pd.DataFrame) -> pd.DataFrame:
    working_df = cases_df.copy()
    working_df["derived_queue"] = working_df["violation_category"].apply(map_queue)
    working_df["priority_normalized"] = working_df["priority"].apply(normalize_priority)

    queue_configs = [
        {"Queue": "High Risk", "sla_target": 8, "base_wait": 5.8, "queue_bias": 1.2},
        {"Queue": "Youth Safety", "sla_target": 6, "base_wait": 5.0, "queue_bias": 1.5},
        {"Queue": "Fraud", "sla_target": 8, "base_wait": 4.0, "queue_bias": -1.2},
        {"Queue": "General Review", "sla_target": 12, "base_wait": 5.2, "queue_bias": -1.8},
    ]

    rows = []

    for cfg in queue_configs:
        queue_name = cfg["Queue"]
        sla_target = cfg["sla_target"]
        base_wait = cfg["base_wait"]
        queue_bias = cfg["queue_bias"]

        queue_cases = working_df[working_df["derived_queue"] == queue_name].copy()

        pending_cases = int(
            queue_cases["status"].isin(["Pending", "In Review", "Escalated"]).sum()
        )

        high_priority_cases = int(
            queue_cases["priority_normalized"].isin(["Critical", "High"]).sum()
        )

        assigned_reviewers = reviewers_df[
            (reviewers_df["assigned_queue"] == queue_name)
            & (reviewers_df["status"] == "Active")
        ].copy()

        active_reviewers = int(len(assigned_reviewers))
        total_capacity = int(assigned_reviewers["capacity"].sum()) if not assigned_reviewers.empty else 0
        active_cases = int(assigned_reviewers["active_cases"].sum()) if not assigned_reviewers.empty else 0

        utilization_pct = round((active_cases / total_capacity) * 100, 1) if total_capacity > 0 else 0.0

        if pending_cases == 0:
            avg_wait_time = 0.0
        else:
            reviewer_relief = min(active_reviewers * 2.2, 6.5)
            load_factor = pending_cases * 0.7
            priority_factor = high_priority_cases * 0.55
            utilization_factor = utilization_pct / 55 if utilization_pct > 0 else 0.8

            avg_wait_time = round(
                max(
                    base_wait
                    + queue_bias
                    + load_factor
                    + priority_factor
                    + utilization_factor
                    - reviewer_relief,
                    2.5,
                ),
                1,
            )

        status = "At Risk" if avg_wait_time > sla_target else "Healthy"

        if active_reviewers == 0 and pending_cases > 0:
            recommendation = f"No active reviewers assigned to {queue_name}. Assign coverage immediately."
        elif status == "At Risk" and queue_name in ["High Risk", "Youth Safety"]:
            recommendation = f"Prioritize {queue_name} cases and monitor SLA for the next hour."
        elif status == "At Risk":
            recommendation = f"Rebalance reviewer coverage for {queue_name}."
        else:
            recommendation = "Capacity sufficient."

        rows.append(
            {
                "Queue": queue_name,
                "Pending Cases": pending_cases,
                "Active Reviewers": active_reviewers,
                "Avg Wait Time (min)": avg_wait_time,
                "SLA Target (min)": sla_target,
                "Utilization (%)": utilization_pct,
                "Status": status,
                "Recommendation": recommendation,
            }
        )

    return pd.DataFrame(rows)


def get_operational_alerts(queue_df: pd.DataFrame) -> list[str]:
    alerts = []

    for _, row in queue_df.iterrows():
        if row["Status"] == "At Risk":
            alerts.append(
                f"{row['Queue']} queue is above SLA "
                f"({row['Avg Wait Time (min)']} min vs {row['SLA Target (min)']} min). "
                f"{row['Recommendation']}"
            )

    if not alerts:
        alerts.append("All queues operating within SLA.")

    return alerts


def style_status(val):
    if val == "At Risk":
        return "background-color: #ffe5e5; color: #b30000; font-weight: bold;"
    if val == "Healthy":
        return "background-color: #e8f5e9; color: #1b5e20; font-weight: bold;"
    return ""


st.title("📈 Operations Overview")
st.caption("Live view of moderation demand, queue health, workforce allocation, and SLA risk.")

cases_df = load_cases()
reviewers_df = load_reviewers()

if "review_time_mins" in cases_df.columns:
    cases_df["review_time_mins"] = pd.to_numeric(cases_df["review_time_mins"], errors="coerce").fillna(0)

queue_df = build_queue_health(cases_df, reviewers_df)

incoming_volume = int(len(cases_df))
active_reviewers = int((reviewers_df["status"] == "Active").sum()) if not reviewers_df.empty else 0
queue_backlog = int(cases_df["status"].isin(["Pending", "In Review", "Escalated"]).sum())

completed_cases = cases_df[cases_df["review_time_mins"] > 0]
avg_handling_time = round(completed_cases["review_time_mins"].mean(), 1) if not completed_cases.empty else 0.0

completion_rate = (
    cases_df["status"].isin(["Reviewed", "Escalated"]).sum() / len(cases_df)
    if len(cases_df) > 0 else 0
)

sla_risk_queues = int((queue_df["Status"] == "At Risk").sum()) if not queue_df.empty else 0

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Incoming Volume", incoming_volume)
c2.metric("Active Reviewers", active_reviewers)
c3.metric("Queue Backlog", queue_backlog)
c4.metric("SLA Risk Queues", sla_risk_queues)
c5.metric("Avg Handling Time", f"{avg_handling_time} min")
c6.metric("Completion Rate", f"{completion_rate:.1%}")

st.markdown("### Operational Alerts")
for alert in get_operational_alerts(queue_df):
    st.warning(alert)

left, right = st.columns([1.2, 1])

with left:
    st.markdown("### Queue Health")
    display_queue_df = queue_df[
        [
            "Queue",
            "Pending Cases",
            "Active Reviewers",
            "Avg Wait Time (min)",
            "SLA Target (min)",
            "Utilization (%)",
            "Status",
        ]
    ]
    st.dataframe(
        display_queue_df.style.applymap(style_status, subset=["Status"]),
        use_container_width=True,
        hide_index=True,
    )

with right:
    st.markdown("### Workforce Allocation")
    display_cols = [
        "reviewer_name",
        "team",
        "specialization",
        "assigned_queue",
        "active_cases",
        "capacity",
        "utilization_pct",
        "status",
    ]
    existing_cols = [c for c in display_cols if c in reviewers_df.columns]
    st.dataframe(reviewers_df[existing_cols], use_container_width=True, hide_index=True)

st.markdown("### Recommended Actions")
recommendations = queue_df["Recommendation"].tolist() if not queue_df.empty else []
if recommendations:
    for rec in recommendations:
        st.info(rec)
else:
    st.info("No staffing recommendations at the moment.")