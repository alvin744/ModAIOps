import streamlit as st
import pandas as pd
from utils.data_loader import load_cases

st.set_page_config(page_title="Threshold Simulator", page_icon="🎯", layout="wide")

st.title("🎯 Threshold Simulator")
st.caption("Explore the tradeoff between safety coverage, manual review load, and false positives.")

df = load_cases().copy()

st.sidebar.header("Simulation Controls")
threshold = st.sidebar.slider("Risk Threshold", min_value=0, max_value=100, value=75, step=1)
confidence_threshold = st.sidebar.slider("Model Confidence Threshold", min_value=0.0, max_value=1.0, value=0.80, step=0.01)

# Predicted positive = cases above both thresholds
predicted_positive = df[
    (df["risk_score"] >= threshold) &
    (df["model_confidence"] >= confidence_threshold)
]

manual_review = df[
    (df["risk_score"] >= threshold - 10) &
    (df["risk_score"] < threshold)
]

reviewed = df[df["final_decision"].notna() & (df["final_decision"] != "")].copy()

if not reviewed.empty:
    reviewed["actual_positive"] = reviewed["final_decision"].isin(["Restrict", "Suspend", "Escalate"])
    reviewed["predicted_positive"] = (
        (reviewed["risk_score"] >= threshold) &
        (reviewed["model_confidence"] >= confidence_threshold)
    )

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

left, right = st.columns([1, 1])

with left:
    st.subheader("What this threshold means")
    st.write(f"- Cases with **risk score >= {threshold}** and **confidence >= {confidence_threshold:.2f}** are treated as stronger enforcement candidates.")
    st.write(f"- Cases just below the threshold can be routed to **manual review**.")
    st.write("- Raising the threshold usually reduces false positives, but may miss more harmful cases.")
    st.write("- Lowering the threshold usually catches more harmful cases, but increases review load and false positives.")

with right:
    st.subheader("Simulation Summary")
    st.write(f"- True Positives: **{tp}**")
    st.write(f"- False Positives: **{fp}**")
    st.write(f"- False Negatives: **{fn}**")

st.divider()

st.subheader("Cases likely to be auto-actioned")
display_cols = [
    "case_id",
    "violation_category",
    "risk_score",
    "model_confidence",
    "ai_recommendation",
    "status",
    "priority",
]
st.dataframe(predicted_positive[display_cols], use_container_width=True, hide_index=True)

st.subheader("Borderline cases for manual review")
st.dataframe(manual_review[display_cols], use_container_width=True, hide_index=True)