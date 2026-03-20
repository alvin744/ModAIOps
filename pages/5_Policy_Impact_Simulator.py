import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_cases

st.set_page_config(page_title="Policy Impact Simulator", page_icon="⚖️", layout="wide")

st.title("⚖️ Policy Impact Simulator")
st.caption("Simulate how policy threshold changes affect enforcement volume, review load, and moderation quality.")

df = load_cases().copy()

st.sidebar.header("Policy Controls")

selected_category = st.sidebar.selectbox(
    "Violation Category",
    options=["All"] + sorted(df["violation_category"].dropna().unique().tolist()),
)

base_threshold = st.sidebar.slider(
    "Current Enforcement Threshold",
    min_value=0,
    max_value=100,
    value=75,
    step=1,
)

new_threshold = st.sidebar.slider(
    "Proposed Enforcement Threshold",
    min_value=0,
    max_value=100,
    value=65,
    step=1,
)

manual_review_band = st.sidebar.slider(
    "Manual Review Band Width",
    min_value=5,
    max_value=20,
    value=10,
    step=1,
)

filtered_df = df.copy()
if selected_category != "All":
    filtered_df = filtered_df[filtered_df["violation_category"] == selected_category]

reviewed = filtered_df[
    filtered_df["final_decision"].notna() & (filtered_df["final_decision"] != "")
].copy()

if reviewed.empty:
    st.warning("No reviewed cases available for simulation.")
    st.stop()

reviewed["actual_positive"] = reviewed["final_decision"].isin(["Restrict", "Suspend", "Escalate"])


def simulate_policy(data: pd.DataFrame, threshold: int, review_band: int):
    sim_df = data.copy()

    sim_df["auto_action"] = sim_df["risk_score"] >= threshold
    sim_df["manual_review"] = (
        (sim_df["risk_score"] >= threshold - review_band) &
        (sim_df["risk_score"] < threshold)
    )

    tp = ((sim_df["auto_action"] == True) & (sim_df["actual_positive"] == True)).sum()
    fp = ((sim_df["auto_action"] == True) & (sim_df["actual_positive"] == False)).sum()
    fn = ((sim_df["auto_action"] == False) & (sim_df["actual_positive"] == True)).sum()

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0

    return {
        "auto_action_count": int(sim_df["auto_action"].sum()),
        "manual_review_count": int(sim_df["manual_review"].sum()),
        "tp": int(tp),
        "fp": int(fp),
        "fn": int(fn),
        "precision": precision,
        "recall": recall,
    }


base_result = simulate_policy(reviewed, base_threshold, manual_review_band)
new_result = simulate_policy(reviewed, new_threshold, manual_review_band)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Current Policy")
    st.metric("Auto-Action Cases", base_result["auto_action_count"])
    st.metric("Manual Review Cases", base_result["manual_review_count"])
    st.metric("Precision", f"{base_result['precision']:.1%}")
    st.metric("Recall", f"{base_result['recall']:.1%}")

with col2:
    st.subheader("Proposed Policy")
    st.metric("Auto-Action Cases", new_result["auto_action_count"])
    delta_auto = new_result["auto_action_count"] - base_result["auto_action_count"]

    st.metric(
        "Manual Review Cases",
        new_result["manual_review_count"],
        delta=new_result["manual_review_count"] - base_result["manual_review_count"],
    )
    st.metric(
        "Precision",
        f"{new_result['precision']:.1%}",
        delta=f"{(new_result['precision'] - base_result['precision']):.1%}",
    )
    st.metric(
        "Recall",
        f"{new_result['recall']:.1%}",
        delta=f"{(new_result['recall'] - base_result['recall']):.1%}",
    )

st.divider()

summary_col1, summary_col2, summary_col3 = st.columns(3)
summary_col1.metric("Change in Auto-Actions", delta_auto)
summary_col2.metric("Change in False Positives", new_result["fp"] - base_result["fp"])
summary_col3.metric("Change in False Negatives", new_result["fn"] - base_result["fn"])

st.divider()

st.subheader("Policy Tradeoff Summary")

if new_threshold < base_threshold:
    st.write(
        "- Lowering the enforcement threshold is expected to catch more harmful cases earlier, "
        "but may increase false positives and moderation workload."
    )
elif new_threshold > base_threshold:
    st.write(
        "- Raising the enforcement threshold is expected to reduce false positives and auto-actions, "
        "but may allow more harmful cases to remain undetected initially."
    )
else:
    st.write("- The proposed policy threshold is unchanged from the current threshold.")

st.write(
    f"- Current threshold: **{base_threshold}** | Proposed threshold: **{new_threshold}** | "
    f"Manual review band: **{manual_review_band} points below threshold**"
)

st.divider()

chart_df = pd.DataFrame(
    [
        {"Metric": "Auto-Action", "Policy": "Current", "Value": base_result["auto_action_count"]},
        {"Metric": "Auto-Action", "Policy": "Proposed", "Value": new_result["auto_action_count"]},
        {"Metric": "Manual Review", "Policy": "Current", "Value": base_result["manual_review_count"]},
        {"Metric": "Manual Review", "Policy": "Proposed", "Value": new_result["manual_review_count"]},
        {"Metric": "False Positives", "Policy": "Current", "Value": base_result["fp"]},
        {"Metric": "False Positives", "Policy": "Proposed", "Value": new_result["fp"]},
        {"Metric": "False Negatives", "Policy": "Current", "Value": base_result["fn"]},
        {"Metric": "False Negatives", "Policy": "Proposed", "Value": new_result["fn"]},
    ]
)

fig = px.bar(
    chart_df,
    x="Metric",
    y="Value",
    color="Policy",
    barmode="group",
    title="Current vs Proposed Policy Impact",
)
st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Reviewed Cases Used in Simulation")
display_cols = [
    "case_id",
    "violation_category",
    "risk_score",
    "ai_recommendation",
    "final_decision",
    "status",
    "priority",
]
st.dataframe(reviewed[display_cols], use_container_width=True, hide_index=True)