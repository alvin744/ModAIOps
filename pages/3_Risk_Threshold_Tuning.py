import streamlit as st
from utils.data_loader import load_cases

st.set_page_config(page_title="Risk Threshold Tuning", page_icon="🎯", layout="wide")

st.title("🎯 Risk Threshold Tuning")
st.caption("Explore the tradeoff between safety coverage, manual review load, and false positives.")

df = load_cases().copy()

st.sidebar.header("Simulation Controls")
threshold = st.sidebar.slider("Risk Threshold", 0, 100, 75, 1)
confidence_threshold = st.sidebar.slider("Model Confidence Threshold", 0.0, 1.0, 0.80, 0.01)

predicted_positive = df[(df["risk_score"] >= threshold) & (df["model_confidence"] >= confidence_threshold)]
manual_review = df[(df["risk_score"] >= threshold - 10) & (df["risk_score"] < threshold)]
reviewed = df[df["final_decision"].notna() & (df["final_decision"] != "")].copy()

if not reviewed.empty:
    reviewed["actual_positive"] = reviewed["final_decision"].isin(["Restrict", "Suspend", "Escalate"])
    reviewed["predicted_positive"] = (reviewed["risk_score"] >= threshold) & (reviewed["model_confidence"] >= confidence_threshold)
    tp = ((reviewed["predicted_positive"] == True) & (reviewed["actual_positive"] == True)).sum()
    fp = ((reviewed["predicted_positive"] == True) & (reviewed["actual_positive"] == False)).sum()
    fn = ((reviewed["predicted_positive"] == False) & (reviewed["actual_positive"] == True)).sum()
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
else:
    tp = fp = fn = 0
    precision = recall = 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Auto-Action Candidates", len(predicted_positive))
col2.metric("Manual Review Band", len(manual_review))
col3.metric("Precision", f"{precision:.1%}")
col4.metric("Recall", f"{recall:.1%}")

st.divider()
st.dataframe(
    predicted_positive[["case_id", "violation_category", "risk_score", "model_confidence", "ai_recommendation", "status", "priority"]],
    use_container_width=True,
    hide_index=True,
)

st.subheader("Borderline cases for manual review")
st.dataframe(
    manual_review[["case_id", "violation_category", "risk_score", "model_confidence", "ai_recommendation", "status", "priority"]],
    use_container_width=True,
    hide_index=True,
)
