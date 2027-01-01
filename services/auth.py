"""Passwords and login sessions."""
import hashlib
import hmac
import os

import streamlit as st

from database.db import get_user


def _scrypt(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def hash_password(password):
    salt = os.urandom(16)
    return f"{salt.hex()}${_scrypt(password, salt).hex()}"


def verify_password(password, stored):
    salt_hex, hash_hex = stored.split("$")
    attempt = _scrypt(password, bytes.fromhex(salt_hex))
    return hmac.compare_digest(attempt, bytes.fromhex(hash_hex))


def log_in(username, password):
    user = get_user(username.strip())
    if user and verify_password(password, user["password_hash"]):
        st.session_state["user"] = {
            "id": user["id"],
            "username": user["username"],
            "role": user["role"],
        }
        return True
    return False


def log_out():
    st.session_state.pop("user", None)


def current_user():
    return st.session_state.get("user")


def require_role(role):
    """Stop the page unless the logged-in user has this role."""
    user = current_user()
    if not user or user["role"] != role:
        st.error("Please log in with the right account to see this page.")
        st.stop()
