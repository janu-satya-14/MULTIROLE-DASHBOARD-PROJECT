import streamlit as st


if not st.session_state.get("status", False):

    st.warning("Please login first")

elif st.session_state.get("role") != "Student":

    st.warning("Access denied")

else:

    st.title("Welcome to Student Dashboard")