"""Drishti AI entry point. Run with: streamlit run app.py"""
import streamlit as st

from components.admin_dashboard import show_admin_dashboard
from components.applicant_form import show_applicant_page
from components.login import show_login_page
from config import get_api_key
from database.migrate import migrate
from services.ai_evaluator import create_client
from services.auth import current_user, log_out

migrate()


def apply_page():
    api_key = get_api_key()
    if not api_key:
        st.error("Applications are unavailable. Please tell a club member.")
        st.stop()
    show_applicant_page(create_client(api_key))


def review_page():
    st.info("Senior review arrives in phase 7.")


st.title("📸 Drishti AI")
st.subheader("Photography Club Applicant Evaluation System")
st.divider()

user = current_user()
pages = [st.Page(apply_page, title="Apply", url_path="apply", default=True)]

if user is None:
    pages.append(st.Page(show_login_page, title="Staff login", url_path="login"))
elif user["role"] == "admin":
    pages.append(st.Page(show_admin_dashboard, title="Dashboard",
                         url_path="dashboard"))
else:
    pages.append(st.Page(review_page, title="Review", url_path="review"))

if user:
    st.sidebar.write(f"Logged in as {user['username']}")
    st.sidebar.button("Log out", on_click=log_out)

st.navigation(pages).run()
