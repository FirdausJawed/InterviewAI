import streamlit as st
from db.auth import authenticate_user, create_user


def render_sidebar():
    st.sidebar.title("🔐 Login / Signup")

    mode = st.sidebar.radio("Choose", ["Login", "Signup"])

    email = st.sidebar.text_input("Email")
    password = st.sidebar.text_input("Password", type="password")

    if st.sidebar.button("Submit"):

        if mode == "Login":
            user_id = authenticate_user(email, password)
            if user_id:
                st.session_state.user_id = user_id
                st.success("Logged in")
            else:
                st.error("Invalid credentials")

        else:
            user_id = create_user(email, password)
            st.session_state.user_id = user_id
            st.success("Account created")

    return st.session_state.get("user_id")