"""Drishti AI entry point. Run with: streamlit run app.py"""
import streamlit as st

from components.applicant_form import show_applicant_page
from config import get_api_key
from database.db import create_database
from services.ai_evaluator import create_client

create_database()

api_key = get_api_key()

if not api_key:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()

client = create_client(api_key)

st.title("📸 Drishti AI")
st.subheader("Photography Club Applicant Evaluation System")

st.divider()

show_applicant_page(client)
