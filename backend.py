from fastapi import FastAPI, HTTPException
from supabase import create_client

fastapi_obj = FastAPI()


SUPABASE_URL="https://cwldtamjpllnroswopet.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_bclRdVJNexRxr6vGK_IVlQ_MODS10RN"

sup_obj = create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)

#get trainer names
@fastapi_obj.get("/get_trainers")
def get_trainers():

    res = sup_obj.table("users").select(
        "id,name"
    ).eq("role", "Trainer").limit(5).execute()

    return res.data

#get students
@fastapi_obj.get("/get_students/{trainer_id}")
def get_students(trainer_id):

    res = sup_obj.table("student_profile").select(
        "*"
    ).eq("created_by", trainer_id).execute()

    return res.data

#add student
@fastapi_obj.post("/add_student")
def add_student(payload: dict):

    res = sup_obj.table("student_profile").insert(payload).execute()

    return {
        "message": "Student Added Successfully",
        "data": res.data
    }

#update student
@fastapi_obj.put("/update_student/{student_id}")
def update_student(student_id: str, payload: dict):

    trainer_id = payload.pop("created_by")

    res = sup_obj.table("student_profile").update(
        payload
    ).eq("id", student_id).eq(
        "created_by", trainer_id
    ).execute()

    if not res.data:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student Updated Successfully",
        "data": res.data
    }

#delete student
@fastapi_obj.delete("/delete_student/{student_id}/{trainer_id}")
def delete_student(student_id: str, trainer_id: str):

    res = sup_obj.table("student_profile").select(
        "student_resume_path"
    ).eq("id", student_id).eq(
        "created_by", trainer_id
    ).execute()

    if not res.data:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    resume_path = res.data[0]["student_resume_path"]

    sup_obj.table("student_profile").delete().eq(
        "id", student_id
    ).eq("created_by", trainer_id).execute()

    if resume_path:
        sup_obj.storage.from_("student_resumes").remove(
            [resume_path]
        )

    return {"message": "Student Deleted Successfully"}

#
# --------------------------------
# LOGIN
# --------------------------------

@fastapi_obj.post("/login")
def login__(incoming_data_from_login_form: dict):

    matched_row_from_table = sup_obj.table("users").select("*").eq(
        "email", incoming_data_from_login_form["email"]
    ).eq(
        "password", incoming_data_from_login_form["password"]
    ).eq(
        "role", incoming_data_from_login_form["role"]
    ).execute()

    list__ = matched_row_from_table.data

    if len(list__) == 0:

        raise HTTPException(
            status_code=401,
            detail="Invalid email, password or role"
        )

    return {
        "message": "login successful",
        "id": list__[0]["id"],
        "role": list__[0]["role"],
        "email": list__[0]["email"]
    }


# --------------------------------
# REGISTRATION
# --------------------------------

@fastapi_obj.post("/registration")
def reg__(incoming_data_from_reg_form: dict):

    try:

        res_from_table = sup_obj.table("users").insert(
            incoming_data_from_reg_form
        ).execute()

        if res_from_table.data:

            return {
                "message": "successfully registered"
            }

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Email already exists or registration failed"
        )


# --------------------------------
# CREATE TRAINER PROFILE
# --------------------------------

@fastapi_obj.post("/trainer_profiles_create")
def create_profile(incoming_data_from_create_profile_dailog_box: dict):

    try:

        res_from_trainer_profiles_table = sup_obj.table(
            "trainer_profile"
        ).insert(
            incoming_data_from_create_profile_dailog_box
        ).execute()

        if res_from_trainer_profiles_table.data:

            main_res = res_from_trainer_profiles_table.data[0]

            return {
                "message": "profile created successfully",
                "data": main_res
            }

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Profile creation failed"
        )


# --------------------------------
# UPDATE TRAINER PROFILE
# --------------------------------

@fastapi_obj.put("/update_trainer_profile/{incoming_logged_in_trainer_id_for_update_profile}")
def UpdateProfile__(
    incoming_logged_in_trainer_id_for_update_profile: str,
    payload: dict
):

    res = sup_obj.table("trainer_profile").update(
        payload
    ).eq(
        "user_id",
        incoming_logged_in_trainer_id_for_update_profile
    ).execute()

    if not res.data:

        raise HTTPException(
            status_code=404,
            detail="Trainer profile not found"
        )

    main_res = res.data[0]

    return {
        "message": "profile updated successfully",
        "data": main_res
    }


# --------------------------------
# DELETE TRAINER ACCOUNT
# --------------------------------

@fastapi_obj.delete("/delete_trainer/{loggedin_trainer_id}")
def delete_trainer(loggedin_trainer_id: str):

    # Get trainer profile details
    res = sup_obj.table("trainer_profile").select(
        "*"
    ).eq("user_id", loggedin_trainer_id).execute()

    if not res.data:
        raise HTTPException(
            status_code=404,
            detail="Trainer profile not found"
        )

    # Get profile image path if available
    img_url = res.data[0]["profile_img_url"]

    # Delete only trainer profile
    sup_obj.table("trainer_profile").delete().eq(
        "user_id", loggedin_trainer_id
    ).execute()

    # Delete profile image from storage
    if img_url:
        file_name = img_url.split("trainer_profile_pics/")[-1]

        sup_obj.storage.from_("profiles").remove(
            ["trainer_profile_pics/" + file_name]
        )

    return {"message": "Trainer Profile Deleted Successfully"}