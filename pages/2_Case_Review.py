import streamlit as st
import pandas as pd
from utils.data_loader import load_cases, save_cases, load_audit_log, append_audit_log

st.set_page_config(page_title="Case Review", page_icon="🔎", layout="wide")

st.title("🔎 Case Review")
st.caption("Review flagged cases and record moderation decisions.")

if "cases_df" not in st.session_state:
    st.session_state.cases_df = load_cases().copy()

if "review_notes" not in st.session_state:
    st.session_state.review_notes = {}

df = st.session_state.cases_df

case_ids = df["case_id"].tolist()
selected_case_id = st.selectbox("Select a case", case_ids)

case_index = df[df["case_id"] == selected_case_id].index[0]
case = df.loc[case_index]

left, right = st.columns([2, 1])

with left:
    st.subheader("Case Details")
    st.write(f"**Case ID:** {case['case_id']}")
    st.write(f"**Case Type:** {case['case_type']}")
    st.write(f"**Content Type:** {case['content_type']}")
    st.write(f"**Account ID:** {case['account_id']}")
    st.write(f"**Region / Language:** {case['region']} / {case['language']}")
    st.write(f"**Violation Category:** {case['violation_category']}")
    st.write(f"**Policy Tag:** {case['policy_tag']}")
    st.write(f"**Signals:** {case['signals']}")

with right:
    st.subheader("AI Risk Summary")
    st.metric("Risk Score", int(case["risk_score"]))
    st.metric("Model Confidence", f"{float(case['model_confidence']):.2f}")
    st.write(f"**AI Recommendation:** {case['ai_recommendation']}")
    st.write(f"**Priority:** {case['priority']}")
    st.write(f"**Status:** {case['status']}")
    st.write(f"**Repeat Offender:** {case['is_repeat_offender']}")
    st.write(f"**Appeal Flag:** {case['appeal_flag']}")

st.divider()

st.subheader("Reviewer Action")

reviewer_name = st.selectbox(
    "Reviewer",
    ["Alice Tan", "Ben Lee", "Chloe Ng", "David Lim"],
    index=0,
)

default_note = st.session_state.review_notes.get(
    selected_case_id,
    case.get("reviewer_notes", "") if pd.notna(case.get("reviewer_notes", "")) else ""
)

reviewer_notes = st.text_area(
    "Reviewer Notes",
    value=default_note,
    placeholder="Add moderation notes here...",
    height=120,
)

st.session_state.review_notes[selected_case_id] = reviewer_notes


def update_case(decision: str, status: str):
    st.session_state.cases_df.loc[case_index, "final_decision"] = decision
    st.session_state.cases_df.loc[case_index, "status"] = status
    st.session_state.cases_df.loc[case_index, "reviewer_notes"] = st.session_state.review_notes.get(selected_case_id, "")
    st.session_state.cases_df.loc[case_index, "assigned_reviewer"] = reviewer_name

    save_cases(st.session_state.cases_df)

    append_audit_log(
        case_id=selected_case_id,
        action=decision,
        status=status,
        reviewer=reviewer_name,
        reviewer_notes=st.session_state.review_notes.get(selected_case_id, ""),
    )


col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("Approve", use_container_width=True):
        update_case("Approve", "Reviewed")
        st.success(f"Case {selected_case_id} marked as Approve")

with col2:
    if st.button("Restrict", use_container_width=True):
        update_case("Restrict", "Reviewed")
        st.warning(f"Case {selected_case_id} marked as Restrict")

with col3:
    if st.button("Escalate", use_container_width=True):
        update_case("Escalate", "Escalated")
        st.info(f"Case {selected_case_id} escalated")

with col4:
    if st.button("Suspend / Remove", use_container_width=True):
        update_case("Suspend", "Reviewed")
        st.error(f"Case {selected_case_id} marked as Suspend")

st.divider()

updated_case = st.session_state.cases_df.loc[case_index]

st.subheader("Updated Review State")
state_col1, state_col2, state_col3 = st.columns(3)
state_col1.write(f"**Status:** {updated_case['status']}")
state_col2.write(
    f"**Final Decision:** {updated_case['final_decision'] if pd.notna(updated_case['final_decision']) and updated_case['final_decision'] != '' else 'Not decided'}"
)
state_col3.write(
    f"**Reviewer Notes Saved:** {'Yes' if str(updated_case.get('reviewer_notes', '')).strip() else 'No'}"
)

st.divider()

st.subheader("Case Context")
st.write(f"**Assigned Reviewer:** {updated_case['assigned_reviewer']}")
st.write(f"**Created At:** {updated_case['created_at']}")
st.write(f"**Review Time (mins):** {updated_case['review_time_mins']}")

if "reviewer_notes" in updated_case and pd.notna(updated_case["reviewer_notes"]) and str(updated_case["reviewer_notes"]).strip():
    st.write(f"**Latest Reviewer Notes:** {updated_case['reviewer_notes']}")

st.divider()

st.subheader("Audit Log / Review History")
audit_df = load_audit_log()
case_audit = audit_df[audit_df["case_id"] == selected_case_id].copy()

if not case_audit.empty:
    case_audit = case_audit.sort_values("timestamp", ascending=False)
    st.dataframe(
        case_audit[["audit_id", "action", "status", "reviewer", "reviewer_notes", "timestamp"]],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No audit history yet for this case.")