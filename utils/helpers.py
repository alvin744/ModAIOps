import pandas as pd


def format_confidence(value) -> str:
    try:
        return f"{float(value):.2f}"
    except (TypeError, ValueError):
        return "0.00"


def format_risk_score(value) -> int:
    try:
        return int(round(float(value)))
    except (TypeError, ValueError):
        return 0


def get_priority_from_risk(risk_score: float) -> str:
    if risk_score >= 90:
        return "Critical"
    if risk_score >= 75:
        return "High"
    if risk_score >= 50:
        return "Medium"
    return "Low"


def normalize_text(value) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip()


def safe_bool(value) -> bool:
    if isinstance(value, bool):
        return value
    if pd.isna(value):
        return False
    return str(value).strip().lower() in ["true", "1", "yes", "y"]


def get_case_summary(case: pd.Series) -> str:
    case_id = normalize_text(case.get("case_id", ""))
    category = normalize_text(case.get("violation_category", "Unknown"))
    recommendation = normalize_text(case.get("ai_recommendation", "N/A"))
    risk_score = format_risk_score(case.get("risk_score", 0))

    return f"{case_id} | {category} | Risk {risk_score} | AI: {recommendation}"