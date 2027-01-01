"""Admin pages. Charts, filters and export come in phase 6."""
import json

import streamlit as st

from database.db import get_applicant, get_latest_evaluation, list_applicants
from services.auth import require_role


def show_admin_dashboard():
    require_role("admin")
    st.header("Applications")

    applicants = list_applicants()
    if not applicants:
        st.info("No applications yet.")
        return

    st.metric("Total applicants", len(applicants))
    st.dataframe(applicants, hide_index=True)

    labels = {a["id"]: f"#{a['id']} {a['name']}" for a in applicants}
    applicant_id = st.selectbox("View applicant", list(labels),
                                format_func=labels.get)
    show_report(applicant_id)


def show_report(applicant_id):
    applicant = get_applicant(applicant_id)

    # st.text shows applicant input as plain text, never as links or images.
    for field in ("name", "experience", "camera", "skills",
                  "motivation", "teamwork"):
        st.caption(field.title())
        st.text(applicant[field] or "-")

    evaluation = get_latest_evaluation(applicant_id)
    if evaluation is None:
        st.info(f"Total: {applicant['total_score']}. "
                "Detailed scores were not recorded.")
        st.text(applicant["recommendation"] or "-")
        return

    if evaluation["status"] == "failed":
        st.warning("AI evaluation failed. The application is saved.")
        st.text(evaluation["error"])
        return

    criteria = ("photography_interest", "creativity", "motivation", "teamwork")
    for column, key in zip(st.columns(4), criteria):
        column.metric(key.replace("_", " ").title(), f"{evaluation[key]}/25")
    st.metric("Total Score", f"{evaluation['total_score']}/100")

    st.subheader("Strengths")
    for item in json.loads(evaluation["strengths_json"]):
        st.text(f"- {item}")
    st.subheader("Areas for Improvement")
    for item in json.loads(evaluation["improvements_json"]):
        st.text(f"- {item}")
    st.subheader("AI Recommendation")
    st.text(evaluation["recommendation"])
