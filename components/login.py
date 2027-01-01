"""Staff login page."""
import streamlit as st

from services.auth import log_in


def show_login_page():
    st.header("Staff login")
    with st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")
    if submitted:
        if log_in(username, password):
            st.rerun()
        else:
            st.error("Wrong username or password.")
