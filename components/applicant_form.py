"""The public application page."""
import logging
import uuid

import streamlit as st

from database.db import (is_evaluated, save_application, save_evaluation,
                         save_failed_evaluation)
from services.ai_evaluator import evaluate_applicant
from services.image_processor import extract_photo_metadata


logger = logging.getLogger(__name__)


def show_applicant_page(client):
    st.header("📸 Applicant Photo Screening")

    uploaded_photo = st.file_uploader(
        "Upload applicant photograph",
        type=["jpg", "jpeg", "png"]
    )



    if uploaded_photo is not None:

        st.success("Photo uploaded successfully!")

        try:

            metadata = extract_photo_metadata(uploaded_photo)

            if metadata:

                st.subheader("Photo Metadata")

                for key, value in metadata.items():
                    st.write(f"**{key}:** {value}")

                st.divider()

                st.subheader("🔍 Photo Authenticity Signal Report")

                important_fields = [
                    "Camera Model",
                    "Capture Date",
                    "ISO",
                    "Aperture",
                    "Shutter Speed"
                ]

                available_fields = []
                missing_fields = []

                for field in important_fields:

                    if field in metadata:
                        available_fields.append(field)

                    else:
                        missing_fields.append(field)

                st.write(
                    f"Available metadata: "
                    f"{len(available_fields)}/5"
                )

                if missing_fields:

                    st.warning("Some important metadata is missing.")

                    st.write("Missing fields:")

                    for field in missing_fields:
                        st.write("•", field)

                else:

                    st.success(
                        "All selected metadata fields are available."
                    )

                st.info(
                    "Metadata availability is only an indicator. "
                    "It cannot prove that the applicant captured this "
                    "photograph. Metadata can be edited or removed."
                )

            else:

                st.warning("No EXIF metadata found in this photograph.")

                st.info(
                    "This does not prove that the photograph is borrowed."
                )

        except Exception:

            logger.exception("Could not read photo metadata")

            st.error("Could not read this photo's metadata.")


    st.divider()



    st.header("Applicant Information")

    name = st.text_input(
        "Applicant Name",
        key="applicant_name"
    )

    experience = st.text_input(
        "Photography Experience",
        placeholder="Example: 1 year",
        key="photography_experience"
    )

    camera = st.text_input(
        "Camera Used",
        placeholder="Example: Smartphone / DSLR",
        key="camera_used"
    )

    skills = st.text_area(
        "Photography Skills",
        key="photography_skills"
    )

    motivation = st.text_area(
        "Why do you want to join Drishti?",
        placeholder="Tell us why you want to join the photography club...",
        key="applicant_motivation"
    )

    teamwork = st.text_area(
        "Describe your teamwork experience",
        key="teamwork_experience"
    )

    st.divider()

    st.write("Fill in the applicant details above.")

    st.divider()



    if st.button("Submit Application", type="primary"):

        # Validate required fields
        missing_fields = []

        if not (name or "").strip():
            missing_fields.append("Applicant Name")

        if not (experience or "").strip():
            missing_fields.append("Photography Experience")

        if not (motivation or "").strip():
            missing_fields.append("Motivation")

        # Stop if required fields are missing
        if missing_fields:

            st.warning(
                "Please fill in: " + ", ".join(missing_fields)
            )

        else:

            submit_application(client, (
                name, experience, camera, skills, motivation, teamwork
            ))


def submit_application(client, fields):
    # The same answers clicked twice keep the same ID, so only one row.
    if st.session_state.get("last_fields") != fields:
        st.session_state["last_fields"] = fields
        st.session_state["submission_id"] = str(uuid.uuid4())

    try:
        applicant_id = save_application(
            st.session_state["submission_id"], *fields)
    except Exception:
        logger.exception("Could not save the application")
        st.error("Your application could not be saved. Please try again.")
        return

    if not is_evaluated(applicant_id):
        try:
            with st.spinner("Submitting your application..."):
                evaluation, total_score = evaluate_applicant(client, *fields)
                save_evaluation(applicant_id, evaluation, total_score)
        except Exception as error:
            logger.exception("Evaluation failed")
            save_failed_evaluation(applicant_id, type(error).__name__)

    st.success("Your application has been received. Thank you!")
