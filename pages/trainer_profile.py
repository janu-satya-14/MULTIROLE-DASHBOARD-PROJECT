import streamlit as st
from supabase import create_client
import requests
import uuid

SUPABASE_URL="https://cwldtamjpllnroswopet.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_bclRdVJNexRxr6vGK_IVlQ_MODS10RN"

sup_obj = create_client(
    SUPABASE_URL,
    SUPABASE_PUBLISHABLE_KEY
)


st.title("Trainer Profile")


# --------------------------------
# CHECK LOGIN
# --------------------------------

if not st.session_state.get("status", False):

    st.warning("Please login first")
    st.stop()

if st.session_state.get("role") != "Trainer":

    st.warning("Access denied")
    st.stop()


# --------------------------------
# FETCH TRAINER PROFILE
# --------------------------------

matched_profile_row = sup_obj.table(
    "trainer_profile"
).select("*").eq(
    "user_id",
    st.session_state["id"]
).execute()


# --------------------------------
# CREATE PROFILE
# --------------------------------

@st.dialog("Create Trainer Profile")
def CreateProfile():

    st.subheader("Trainer Profile Form")

    spec = st.text_input(
        "Specialization",
        placeholder="Enter Specialization"
    )

    exp = st.number_input(
        "Experience",
        min_value=0,
        step=1
    )

    l_url = st.text_input(
        "LinkedIn URL",
        placeholder="Enter LinkedIn URL"
    )

    pic = st.file_uploader(
        "Profile Picture",
        type=["jpg", "jpeg", "png"]
    )

    btn = st.button("Create")

    if btn:

        if not spec.strip() or not l_url.strip() or pic is None:

            st.error("Please fill all fields and upload a picture")

        else:

            try:

                file_name = "trainer_profile_pics/" + str(uuid.uuid4()) + "_" + pic.name

                sup_obj.storage.from_("profiles").upload(
                    file_name,
                    pic.getvalue()
                )

                img_url = sup_obj.storage.from_(
                    "profiles"
                ).get_public_url(file_name)

                payload = {
                    "trainer_spec": spec,
                    "trainer_exp": int(exp),
                    "trainer_linked_url": l_url,
                    "user_id": st.session_state["id"],
                    "profile_img_url": img_url
                }

                res = requests.post(
                    "http://127.0.0.1:8000/trainer_profiles_create",
                    json=payload
                )

                if res.status_code == 200:

                    st.success("Profile created successfully!")

                    st.rerun()

                else:

                    st.error(res.json().get("detail", "Profile creation failed"))

            except Exception as e:

                st.error(f"Error: {e}")


# --------------------------------
# UPDATE PROFILE
# --------------------------------

@st.dialog("Update Trainer Profile")
def UpdateProfile(incoming_logged_in_trainer_id_for_update_profile):

    profile_data = matched_profile_row.data[0]

    st.subheader("Update Trainer Profile")

    spec = st.text_input(
        "Specialization",
        value=profile_data["trainer_spec"]
    )

    exp = st.number_input(
        "Experience",
        min_value=0,
        value=profile_data["trainer_exp"],
        step=1
    )

    l_url = st.text_input(
        "LinkedIn URL",
        value=profile_data["trainer_linked_url"]
    )

    # Display existing picture

    if profile_data["profile_img_url"]:

        st.image(
            profile_data["profile_img_url"],
            width=200,
            caption="Current Profile Picture"
        )

    pic = st.file_uploader(
        "Upload New Profile Picture (Optional)",
        type=["jpg", "jpeg", "png"]
    )

    btn = st.button("Update")

    if btn:

        if not spec.strip() or not l_url.strip():

            st.error("Please fill all fields")

        else:

            try:

                existing_img_url = profile_data["profile_img_url"]

                new_trainer_profile_image_url = existing_img_url

                if pic is not None:

                    file_name = "trainer_profile_pics/" + str(uuid.uuid4()) + "_" + pic.name

                    sup_obj.storage.from_("profiles").upload(
                        file_name,
                        pic.getvalue()
                    )

                    new_trainer_profile_image_url = sup_obj.storage.from_(
                        "profiles"
                    ).get_public_url(file_name)

                payload = {
                    "trainer_spec": spec,
                    "trainer_exp": int(exp),
                    "trainer_linked_url": l_url,
                    "user_id": st.session_state["id"],
                    "profile_img_url": new_trainer_profile_image_url
                }

                res = requests.put(
                    f"http://127.0.0.1:8000/update_trainer_profile/{incoming_logged_in_trainer_id_for_update_profile}",
                    json=payload
                )

                if res.status_code == 200:

                    # Delete old picture if a new one was uploaded

                    if pic is not None and existing_img_url:

                        old_file_path = existing_img_url.split("/profiles/")[-1]

                        sup_obj.storage.from_("profiles").remove(
                            [old_file_path]
                        )

                    st.success("Profile updated successfully!")

                    st.rerun()

                else:

                    st.error(res.json().get("detail", "Update failed"))

            except Exception as e:

                st.error(f"Error: {e}")


# --------------------------------
# DELETE TRAINER ACCOUNT
# --------------------------------
@st.dialog("Delete Trainer Profile")
def DeleteProfile():

    st.warning(
        "Are you sure you want to delete your trainer profile? "
        "Your account and student details will remain safe."
    )

    confirm_btn = st.button("Confirm Delete")

    if confirm_btn:

        try:

            loggedin_trainer_id = st.session_state["id"]

            res = requests.delete(
                f"http://127.0.0.1:8000/delete_trainer/{loggedin_trainer_id}"
            )

            if res.status_code == 200:

                st.success("Trainer profile deleted successfully!")

                st.rerun()

            else:

                st.error(res.json().get("detail", "Deletion failed"))

        except Exception as e:

            st.error(f"Error: {e}")

# --------------------------------
# DISPLAY PROFILE DETAILS
# --------------------------------

if len(matched_profile_row.data) == 0:

    st.write("No profile details found")

    c_p_btn = st.button("Create Profile")

    if c_p_btn:

        CreateProfile()

else:

    profile_data = matched_profile_row.data[0]

    st.subheader("Your Profile Details")

    st.write("Specialization:", profile_data["trainer_spec"])

    st.write("Experience:", profile_data["trainer_exp"], "Years")

    st.write("LinkedIn URL:", profile_data["trainer_linked_url"])

    if profile_data["profile_img_url"]:

        st.image(
            profile_data["profile_img_url"],
            width=200
        )

    st.divider()

    cl1, cl2 = st.columns(2)

    with cl1:

        u_p_btn = st.button("Update Profile")

        if u_p_btn:

            UpdateProfile(st.session_state["id"])

    with cl2:

        d_p_btn = st.button("Delete Profile")

        if d_p_btn:

            DeleteProfile()