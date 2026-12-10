import streamlit as st
import requests
from supabase import create_client
import uuid
import pandas as pd


SUPABASE_URL="https://cwldtamjpllnroswopet.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_bclRdVJNexRxr6vGK_IVlQ_MODS10RN"

sup_obj = create_client(
    SUPABASE_URL,
    SUPABASE_PUBLISHABLE_KEY
)


if "status" not in st.session_state or st.session_state["status"] == False:
    st.warning("Please Login First")
    st.stop()

if st.session_state["role"] != "Trainer":
    st.error("Access Denied")
    st.stop()


trainer_id = st.session_state["id"]


st.title("My Students")


# Fetch Students

res_from_be = requests.get(
    f"http://127.0.0.1:8000/get_students/{trainer_id}"
)

students_data = res_from_be.json()

if isinstance(students_data, dict):

    if "data" in students_data:
        students_data = students_data["data"]

    else:
        st.error("Backend Response:")
        st.write(students_data)
        st.stop()


# Fetch Trainers

trainer_res = requests.get(
    "http://127.0.0.1:8000/get_trainers"
)

trainers_data = trainer_res.json()

trainer_names = [
    trainer["name"] for trainer in trainers_data
]


# Display success message after rerun

if "student_msg" in st.session_state:
    st.success(st.session_state["student_msg"])
    del st.session_state["student_msg"]


# Display Students
# Display Students

if len(students_data) == 0:

    st.info("Please add atleast one student to see the data")

else:

    df = pd.DataFrame(students_data)

    df = df[
        [
            "id",
            "student_name",
            "student_course",
            "student_trainer_name",
            "student_resume_path"
        ]
    ]

    df.columns = [
        "Student ID",
        "Student Name",
        "Student Course",
        "Trainer Name",
        "Resume Path"
    ]

    st.dataframe(df, use_container_width=True)
# Add Student Dialog

@st.dialog("Add Student")
def AddStudent():

    with st.form("AddStudentForm"):

        student_name = st.text_input(
            "Student Name"
        )

        student_course = st.text_input(
            "Student Course"
        )

        student_trainer_name = st.selectbox(
            "Select Trainer",
            trainer_names
        )

        student_resume = st.file_uploader(
            "Upload Student Resume",
            type=["pdf", "doc", "docx"]
        )

        add_btn = st.form_submit_button("Add")

        if add_btn:

            if student_name == "" or student_course == "":
                st.error("Please fill all the fields")

            elif student_resume is None:
                st.error("Please upload student resume")

            else:

                file_name = (
                    "student_resumes/"
                    + str(uuid.uuid4())
                    + "_"
                    + student_resume.name
                )

                sup_obj.storage.from_(
                    "student_resumes"
                ).upload(
                    file_name,
                    student_resume.getvalue()
                )

                payload = {
                    "student_name": student_name,
                    "student_course": student_course,
                    "student_trainer_name": student_trainer_name,
                    "student_resume_path": file_name,
                    "created_by": trainer_id
                }

                res_from_be = requests.post(
                    "http://127.0.0.1:8000/add_student",
                    json=payload
                )

                if res_from_be.status_code == 200:

                    st.session_state["student_msg"] = (
                        "Successfully Added Student!"
                    )

                    st.rerun()

                else:

                    sup_obj.storage.from_(
                        "student_resumes"
                    ).remove([file_name])

                    st.error("Unable to Add Student")


# Update Student Dialog

@st.dialog("Update Student")
def UpdateStudent():

    student_options = {
        student["student_name"] + " - " + student["id"][:8]: student
        for student in students_data
    }

    selected_student_name = st.selectbox(
        "Select Student",
        list(student_options.keys())
    )

    selected_student = student_options[
        selected_student_name
    ]

    with st.form("UpdateStudentForm"):

        student_name = st.text_input(
            "Student Name",
            value=selected_student["student_name"]
        )

        student_course = st.text_input(
            "Student Course",
            value=selected_student["student_course"]
        )

        student_trainer_name = st.selectbox(
            "Select Trainer",
            trainer_names,
            index=(
                trainer_names.index(
                    selected_student["student_trainer_name"]
                )
                if selected_student["student_trainer_name"] in trainer_names
                else 0
            )
        )

        student_resume = st.file_uploader(
            "Upload New Resume (Optional)",
            type=["pdf", "doc", "docx"]
        )

        update_btn = st.form_submit_button("Update")

        if update_btn:

            payload = {
                "student_name": student_name,
                "student_course": student_course,
                "student_trainer_name": student_trainer_name,
                "created_by": trainer_id
            }

            new_file_name = None

            if student_resume is not None:

                new_file_name = (
                    "student_resumes/"
                    + str(uuid.uuid4())
                    + "_"
                    + student_resume.name
                )

                sup_obj.storage.from_(
                    "student_resumes"
                ).upload(
                    new_file_name,
                    student_resume.getvalue()
                )

                payload["student_resume_path"] = new_file_name

            res_from_be = requests.put(
                f"http://127.0.0.1:8000/update_student/{selected_student['id']}",
                json=payload
            )

            if res_from_be.status_code == 200:

                if new_file_name and selected_student["student_resume_path"]:

                    sup_obj.storage.from_(
                        "student_resumes"
                    ).remove(
                        [selected_student["student_resume_path"]]
                    )

                st.session_state["student_msg"] = (
                    "Successfully Updated Student!"
                )

                st.rerun()

            else:

                if new_file_name:
                    sup_obj.storage.from_(
                        "student_resumes"
                    ).remove([new_file_name])

                st.error("Unable to Update Student")


# Delete Student Dialog

@st.dialog("Delete Student")
def DeleteStudent():

    student_options = {
        student["student_name"] + " - " + student["id"][:8]: student
        for student in students_data
    }

    selected_student_name = st.selectbox(
        "Select Student",
        list(student_options.keys())
    )

    selected_student = student_options[
        selected_student_name
    ]

    st.warning(
        "Are you sure you want to delete this student?"
    )

    delete_btn = st.button("Delete")

    if delete_btn:

        res_from_be = requests.delete(
            f"http://127.0.0.1:8000/delete_student/{selected_student['id']}/{trainer_id}"
        )

        if res_from_be.status_code == 200:

            st.session_state["student_msg"] = (
                "Successfully Deleted Student!"
            )

            st.rerun()

        else:

            st.error("Unable to Delete Student")


# Three Buttons

col1, col2, col3 = st.columns(3)


with col1:

    if st.button("Add Student", use_container_width=True):

        if len(trainer_names) == 0:
            st.warning("No trainers found")

        else:
            AddStudent()


with col2:

    if st.button("Update Student", use_container_width=True):

        if len(students_data) == 0:
            st.warning("No students available to update")

        elif len(trainer_names) == 0:
            st.warning("No trainers found")

        else:
            UpdateStudent()


with col3:

    if st.button("Delete Student", use_container_width=True):

        if len(students_data) == 0:
            st.warning("No students available to delete")

        else:
            DeleteStudent()