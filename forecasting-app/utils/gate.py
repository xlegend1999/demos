"""A shared password in front of the app.

The password is read from Streamlit's secrets, never from the code:
    password = "..."
in the host's Secrets box, or in .streamlit/secrets.toml on your own computer.
"""

import hmac
import time

import streamlit as st


def require_password() -> None:
    """Show the password form, and stop the page there until it's right."""
    if st.session_state.get("signed_in"):
        return
    try:
        password = str(st.secrets["password"]).strip()
    except (KeyError, FileNotFoundError):
        password = ""

    _, middle, _ = st.columns([1, 1.2, 1])
    with middle:
        st.title("Demand lab", anchor=False)
        if not password:
            st.error("No password has been set up for this app yet, so it stays closed.")
            st.stop()
        with st.form("sign_in"):
            attempt = st.text_input("Password", type="password", key="password_attempt")
            submitted = st.form_submit_button("Sign in", type="primary")
        if submitted:
            if hmac.compare_digest(attempt.strip().encode(), password.encode()):
                st.session_state.signed_in = True
                st.rerun()
            time.sleep(1)  # slows down guessing
            st.error("That password isn't right.")
    st.stop()
