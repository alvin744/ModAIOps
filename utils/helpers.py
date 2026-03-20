import pandas as pd


PRIORITY_ORDER = {
    "Critical": 4,
    "High": 3,
    "Medium": 2,
    "Low": 1,
    "Besar": 3,
}


QUEUE_CONFIG = {
    "Fraud": {"queue": "Fraud", "sla_minutes": 8},
    "Teen Safety": {"queue": "Youth Safety", "sla_minutes": 6},
    "Violence": {"queue": "High Risk", "sla_minutes": 8},
    "Sexual Content": {"queue": "High Risk", "sla_minutes": 8},
    "Hate / Harassment": {"queue": "General Review", "sla_minutes": 12},
    "Impersonation": {"queue": "General Review", "sla_minutes": 12},
    "Spam": {"queue": "General Review", "sla_minutes": 12},
}


QUEUE_DEFAULTS = {
    "High Risk": 8,
    "Fraud": 8,
    "Youth Safety": 6,
    "General Review": 12,
}



def get_queue_name(category: str) -> str:
    return QUEUE_CONFIG.get(category, {}).get("queue", "General Review")



def get_sla_minutes(category: str) -> int:
    queue_name = get_queue_name(category)
    return QUEUE_CONFIG.get(category, {}).get("sla_minutes", QUEUE_DEFAULTS.get(queue_name, 12))



def calculate_wait_minutes(created_at_series: pd.Series) -> pd.Series:
    now = pd.Timestamp.now().floor("min")
    created = pd.to_datetime(created_at_series, errors="coerce")
    return ((now - created).dt.total_seconds() / 60).fillna(0).round(1)



def get_priority_rank(priority: str) -> int:
    return PRIORITY_ORDER.get(str(priority), 0)



def recommend_staffing(pending_cases: int, active_reviewers: int) -> str:
    if active_reviewers <= 0:
        return "No reviewers assigned - add coverage"
    ratio = pending_cases / active_reviewers
    if ratio >= 6:
        needed = max(1, round((pending_cases / 4) - active_reviewers))
        return f"Understaffed - add {needed} reviewers"
    if ratio <= 2:
        movable = max(1, round(active_reviewers * 0.2))
        return f"Over-capacity - reassign {movable} reviewers"
    return "Capacity sufficient"



def get_queue_health(cases_df: pd.DataFrame, reviewers_df: pd.DataFrame) -> pd.DataFrame:
    open_df = cases_df[cases_df["status"].isin(["Pending", "In Review", "Escalated"])].copy()
    if open_df.empty:
        return pd.DataFrame(
            columns=[
                "Queue",
                "Pending Cases",
                "Avg Wait Time (min)",
                "SLA Target (min)",
                "Active Reviewers",
                "Utilization (%)",
                "Status",
                "Recommendation",
            ]
        )

    open_df["Queue"] = open_df["violation_category"].apply(get_queue_name)
    open_df["wait_mins"] = calculate_wait_minutes(open_df["created_at"])
    open_df["sla_target"] = open_df["violation_category"].apply(get_sla_minutes)

    queue_rows = []
    for queue_name, queue_df in open_df.groupby("Queue"):
        active_reviewers = 0
        utilization = 0
        if not reviewers_df.empty:
            reviewer_subset = reviewers_df[reviewers_df["assigned_queue"] == queue_name]
            active_reviewers = int((reviewer_subset["status"] == "Active").sum())
            if not reviewer_subset.empty:
                utilization = round(reviewer_subset["utilization_pct"].mean(), 1)

        pending_cases = int(len(queue_df))
        avg_wait = round(queue_df["wait_mins"].mean(), 1)
        sla_target = int(queue_df["sla_target"].mode().iloc[0])
        status = "At Risk" if avg_wait > sla_target else "Healthy"
        recommendation = recommend_staffing(pending_cases, active_reviewers)

        queue_rows.append(
            {
                "Queue": queue_name,
                "Pending Cases": pending_cases,
                "Avg Wait Time (min)": avg_wait,
                "SLA Target (min)": sla_target,
                "Active Reviewers": active_reviewers,
                "Utilization (%)": utilization,
                "Status": status,
                "Recommendation": recommendation,
            }
        )

    return pd.DataFrame(queue_rows).sort_values(["Status", "Pending Cases"], ascending=[False, False])



def get_operational_alerts(queue_df: pd.DataFrame) -> list[str]:
    alerts: list[str] = []
    if queue_df.empty:
        return ["No queue data available."]

    risk_rows = queue_df[queue_df["Status"] == "At Risk"]
    for _, row in risk_rows.iterrows():
        alerts.append(
            f"{row['Queue']} queue is above SLA ({row['Avg Wait Time (min)']} min vs {row['SLA Target (min)']} min). {row['Recommendation']}."
        )

    heavy_rows = queue_df[queue_df["Pending Cases"] >= 4]
    for _, row in heavy_rows.iterrows():
        if row["Queue"] == "Youth Safety":
            alerts.append("Youth Safety volume is elevated. Prioritize specialist reviewer coverage.")
        if row["Queue"] == "High Risk":
            alerts.append("High Risk queue backlog is building. Route critical cases to senior reviewers first.")

    if not alerts:
        alerts.append("All queues are operating within target thresholds.")

    deduped = []
    for alert in alerts:
        if alert not in deduped:
            deduped.append(alert)
    return deduped
