import pandas as pd


def get_total_cases(df: pd.DataFrame) -> int:
    return len(df)


def get_pending_cases(df: pd.DataFrame) -> int:
    return int(df["status"].isin(["Pending", "In Review"]).sum())


def get_high_risk_cases(df: pd.DataFrame) -> int:
    return int((df["risk_score"] >= 75).sum())


def get_escalated_cases(df: pd.DataFrame) -> int:
    return int((df["status"] == "Escalated").sum())


def get_avg_review_time(df: pd.DataFrame) -> float:
    reviewed = df[df["review_time_mins"] > 0]
    if reviewed.empty:
        return 0.0
    return round(reviewed["review_time_mins"].mean(), 1)


def get_false_positive_rate(df: pd.DataFrame) -> float:
    reviewed = df[df["final_decision"].notna() & (df["final_decision"] != "")]
    if reviewed.empty:
        return 0.0

    false_positives = reviewed[
        (reviewed["ai_recommendation"].isin(["Restrict", "Suspend", "Escalate"]))
        & (reviewed["final_decision"] == "Approve")
    ]
    return round((len(false_positives) / len(reviewed)) * 100, 1)


def get_top_categories(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("violation_category")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )