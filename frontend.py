import streamlit as st
import requests

st.title("Malla reddy Students Bootcamp")

if "status" not in st.session_state:
    st.session_state["status"] = False

if "role" not in st.session_state:
    st.session_state["role"] = None

if "id" not in st.session_state:
    st.session_state["id"] = None


t1, t2 = st.tabs(["Login", "Register"])


# LOGIN

with t1:

    with st.form("LoginForm"):

        email = st.text_input("", placeholder="Enter Email")
        password = st.text_input("", type="password", placeholder="Enter password")
        role = st.selectbox("", ["Trainer", "Student"])

        login_btn = st.form_submit_button("Login")

        if login_btn:

            if email == "" or password == "":
                st.error("Please enter email and password")

            else:

                payload = {
                    "email": email,
                    "password": password,
                    "role": role
                }

                res_from_be = requests.post(
                    "http://127.0.0.1:8000/login",
                    json=payload
                )

                if res_from_be.status_code == 200:

                    main_res = res_from_be.json()

                    st.session_state["status"] = True
                    st.session_state["role"] = main_res["role"]
                    st.session_state["id"] = main_res["id"]

                    st.success("Successfully Logged In!")

                    if main_res["role"] == "Trainer":

                        st.switch_page("pages/trainer_dashboard.py")

                    elif main_res["role"] == "Student":

                        st.switch_page("pages/student_dashboard.py")

                    else:

                        st.switch_page("pages/invalid.py")

                else:

                    st.error("Invalid Email or Password")


# REGISTER

with t2:

    with st.form("RegisterForm"):

        name = st.text_input("", placeholder="Enter name")
        email = st.text_input("", placeholder="Enter email")
        password = st.text_input("", placeholder="Enter password", type="password")
        c_password = st.text_input("", placeholder="re-Enter password", type="password")

        role = st.selectbox("", ["Trainer", "Student"], key="register_role")

        reg_btn = st.form_submit_button("Register")

        if reg_btn:

            if name == "" or email == "" or password == "" or c_password == "":

                st.error("Please fill all the fields")

            elif password != c_password:

                st.error("Passwords do not match")

            else:

                payload = {
                    "name": name,
                    "email": email,
                    "password": password,
                    "role": role
                }

                res_from_be = requests.post(
                    "http://127.0.0.1:8000/registration",
                    json=payload
                )

                if res_from_be.status_code == 200:

                    main_res = res_from_be.json()

                    st.success("Registered Successfully!")

                else:

                    st.error("Registration Failed. Email may already exist.")