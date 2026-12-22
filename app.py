import os
import streamlit as st

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field
from typing import List


# Define the evaluation structure
class ApplicantEvaluation(BaseModel):
    name: str
    photography_interest: int = Field(ge=0, le=25)
    creativity: int = Field(ge=0, le=25)
    motivation: int = Field(ge=0, le=25)
    teamwork: int = Field(ge=0, le=25)
    strengths: List[str]
    improvements: List[str]
    recommendation: str


# Connect to Gemini
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)

# Applicant information section
st.header("Applicant Information")

name = st.text_input("Applicant Name")

experience = st.text_input(
    "Photography Experience",
    placeholder="Example: 1 year"
)

camera = st.text_input(
    "Camera Used",
    placeholder="Example: Smartphone / DSLR"
)

skills = st.text_area(
    "Photography Skills",
    placeholder="Describe your photography and editing skills..."
)

motivation = st.text_area(
    "Why do you want to join Drishti?"
)

teamwork = st.text_area(
    "Describe your teamwork experience"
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

        Calculate the total score out of 100.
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
