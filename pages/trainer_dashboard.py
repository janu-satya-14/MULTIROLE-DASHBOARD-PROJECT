import streamlit as st


if not st.session_state.get("status", False):

    st.warning("Please login first")

elif st.session_state.get("role") != "Trainer":

    st.warning("Access denied")

else:

    st.title("Welcome To Trainer Dashboard")

    st.write("Role :-- ", st.session_state["role"])

    st.write("User_ID :-- ", st.session_state["id"])

    st.divider()

    cl1, cl2 = st.columns(2)

    with cl1:

        t_p_btn = st.button("Trainer_Profile")

        if t_p_btn:

            st.switch_page("pages/trainer_profile.py")

    with cl2:

        my_stu_btn = st.button("My_Students")

        if my_stu_btn:

            st.switch_page("pages/trainer_student_features.py")

    cl3, cl4 = st.columns(2)

    with cl3:

        notes_btn = st.button("Notes")

        if notes_btn:

            st.info("Notes functionality will be added soon")

    with cl4:

        tasks_btn = st.button("Tasks")

        if tasks_btn:

            st.info("Tasks functionality will be added soon")