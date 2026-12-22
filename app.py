
import os
import streamlit as st

from dotenv import load_dotenv
from PIL import Image, ExifTags
from google import genai
from pydantic import BaseModel, Field
from typing import List


# 1. Define the evaluation structure
class ApplicantEvaluation(BaseModel):
    name: str
    photography_interest: int = Field(ge=0, le=25)
    creativity: int = Field(ge=0, le=25)
    motivation: int = Field(ge=0, le=25)
    teamwork: int = Field(ge=0, le=25)
    strengths: List[str]
    improvements: List[str]
    recommendation: str


# 2. Extract photo metadata

def format_metadata(tag_name, value):

    if tag_name == "FNumber":
        return f"f/{float(value):.1f}"

    elif tag_name == "ExposureTime":
        exposure = float(value)

        if 0 < exposure < 1:
            reciprocal = round(1 / exposure)

            if abs(exposure - 1 / reciprocal) < 0.000001:
                return f"1/{reciprocal} sec"

        return f"{exposure} sec"

    return str(value)

def extract_photo_metadata(image_file):

    image = Image.open(image_file)
    exif_data = image.getexif()

    metadata = {}

    # Read basic metadata
    for tag_id, value in exif_data.items():

        tag_name = ExifTags.TAGS.get(tag_id, tag_id)

        if tag_name == "Model":
            metadata["Camera Model"] = str(value)

        elif tag_name == "Software":
            metadata["Editing Software"] = str(value)

        elif tag_name == "DateTime":
            metadata["Date Taken"] = str(value)

    # Read detailed camera metadata
    exif_ifd = exif_data.get_ifd(ExifTags.IFD.Exif)

    detailed_tags = {
        "DateTimeOriginal": "Capture Date",
        "ISOSpeedRatings": "ISO",
        "PhotographicSensitivity": "ISO",
        "FNumber": "Aperture",
        "ExposureTime": "Shutter Speed"
    }

    for tag_id, value in exif_ifd.items():

        tag_name = ExifTags.TAGS.get(tag_id, tag_id)

        if tag_name in detailed_tags:
            metadata[detailed_tags[tag_name]] = format_metadata(tag_name, value)

    return metadata


# 3. Connect to Gemini
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)


# 4. Applicant information section
st.header("Applicant Information")
st.divider()


# 5. Applicant photo screening
st.header("📸 Applicant Photo Screening")

uploaded_photo = st.file_uploader(
    "Upload applicant photograph",
    type=["jpg", "jpeg", "png"]
)


# 6. Process uploaded photograph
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
                f"Available metadata: {len(available_fields)}/5"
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

# Applicant information section

st.header("Applicant Information")
st.divider()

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

    if not name or not experience or not motivation:
        st.warning("Please fill in the required applicant details.")

    else:
        prompt = f"""
        You are an evaluator for Drishti Photography Club.

        Evaluate this applicant fairly.

        Name: {name}
        Photography Experience: {experience}
        Camera: {camera}
        Skills: {skills}
        Motivation: {motivation}
        Teamwork: {teamwork}

        Give scores out of 25 for:
        1. Photography interest
        2. Creativity
        3. Motivation
        4. Teamwork

        Give three strengths and two improvements.
        Provide a final recommendation.

        Do not automatically reject any applicant.
        """

        st.info("Evaluating applicant using Gemini AI...")

        try:
            response = client.interactions.create(
                model="gemini-3.8-flash",
                input=prompt,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": ApplicantEvaluation.model_json_schema()
                }
            )

            evaluation = ApplicantEvaluation.model_validate_json(
                response.output_text
            )

            total_score = (
                evaluation.photography_interest
                + evaluation.creativity
                + evaluation.motivation
                + evaluation.teamwork
            )

            st.success("Applicant evaluation completed!")

            st.subheader("📊 Applicant Evaluation Results")

            st.write("Applicant Name:", evaluation.name)

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Photography Interest", f"{evaluation.photography_interest}/25")
            col2.metric("Creativity", f"{evaluation.creativity}/25")
            col3.metric("Motivation", f"{evaluation.motivation}/25")
            col4.metric("Teamwork", f"{evaluation.teamwork}/25")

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
