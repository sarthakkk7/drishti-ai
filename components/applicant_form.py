"""The Version 1 screen: photo screening, form and results."""
import streamlit as st

from database.db import save_applicant
from services.ai_evaluator import evaluate_applicant
from services.image_processor import extract_photo_metadata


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

        except Exception as e:

            st.error(f"Could not read photo metadata: {e}")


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



    if st.button("Evaluate Applicant", type="primary"):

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

            try:

                with st.spinner("Evaluating applicant using Gemini AI..."):

                    evaluation, total_score = evaluate_applicant(
                        client, name, experience, camera, skills,
                        motivation, teamwork
                    )

                    # Save applicant details to SQLite
                    save_applicant(
                        name,
                        experience,
                        camera,
                        skills,
                        motivation,
                        teamwork,
                        total_score,
                        evaluation.recommendation
                    )

                # Display success messages
                st.success("Applicant details saved to database!")

                st.success("Applicant evaluation completed!")

                # Display evaluation results
                st.subheader("📊 Applicant Evaluation Results")

                st.write("Applicant Name:", evaluation.name)

                col1, col2, col3, col4 = st.columns(4)

                col1.metric(
                    "Photography Interest",
                    f"{evaluation.photography_interest}/25"
                )

                col2.metric(
                    "Creativity",
                    f"{evaluation.creativity}/25"
                )

                col3.metric(
                    "Motivation",
                    f"{evaluation.motivation}/25"
                )

                col4.metric(
                    "Teamwork",
                    f"{evaluation.teamwork}/25"
                )

                st.metric("Total Score", f"{total_score}/100")

                st.subheader("💪 Strengths")

                for strength in evaluation.strengths:
                    st.write("✅", strength)

                st.subheader("📈 Areas for Improvement")

                for improvement in evaluation.improvements:
                    st.write("•", improvement)

                st.subheader("🤖 AI Recommendation")

                st.info(evaluation.recommendation)

            except Exception as e:

                st.error(f"Evaluation failed: {e}")
