
import streamlit as st
import pandas as pd

from utils.courses import get_all_courses

from utils.admin_courses import (
    add_course,
    update_course,
    update_course_verification
)


# =====================================
# COURSE FORM FIELDS
# =====================================

def course_form_fields(course=None):

    course = course or {}

    college = st.text_input(
        "University Name",
        value=course.get("college") or "Chanakya University"
    )

    location = st.text_input(
        "Location",
        value=course.get("location") or "Bengaluru"
    )

    course_name = st.text_input(
        "Programme Name",
        value=course.get("course") or ""
    )

    eligibility = st.text_area(
        "Eligibility Requirements",
        value=course.get("eligibility") or "",
        height=120
    )

    col1, col2 = st.columns(2)

    with col1:

        duration = st.text_input(
            "Programme Duration",
            value=course.get("duration") or "",
            placeholder="Example: 3 Years"
        )

    with col2:

        existing_fee = course.get("annual_fee")

        annual_fee = st.number_input(
            "Annual Fee (INR)",
            min_value=0.0,
            max_value=9999999999.99,
            value=(
                float(existing_fee)
                if existing_fee is not None
                else None
            ),
            step=1000.0,
            format="%.2f",
            placeholder="Enter fee if available"
        )

    source_url = st.text_input(
        "Official University Source URL",
        value=course.get("source_url") or (
            "https://chanakyauniversity.edu.in/"
            "undergraduate-programmes/"
        )
    )

    st.caption(
        "Leave duration and annual fee empty "
        "if official information is unavailable."
    )

    return {
        "college": college,
        "location": location,
        "course": course_name,
        "eligibility": eligibility,
        "duration": duration,
        "annual_fee": annual_fee,
        "source_url": source_url
    }


# =====================================
# MANAGE COURSES INTERFACE
# =====================================

def show_manage_courses(client, user):

    if user["role"] != "admin":

        st.error("Access denied.")
        return

    st.title("Manage Courses")

    st.write(
        "Manage university programmes, eligibility "
        "requirements, fees and official references."
    )

    if "admin_course_success" in st.session_state:

        st.success(
            st.session_state.pop("admin_course_success")
        )

    # RETRIEVE COURSES

    result = get_all_courses(client)

    if not result["success"]:

        st.error("Unable to retrieve courses.")
        return

    courses = result["data"]

    verified = sum(
        1 for course in courses
        if course.get("eligibility_verified")
    )

    fee_available = sum(
        1 for course in courses
        if course.get("annual_fee") is not None
    )

    # =====================================
    # COURSE STATISTICS
    # =====================================

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Courses",
        len(courses)
    )

    col2.metric(
        "Verified Eligibility",
        verified
    )

    col3.metric(
        "Requires Verification",
        len(courses) - verified
    )

    col4.metric(
        "Fee Information Available",
        fee_available
    )

    st.divider()

    # =====================================
    # MANAGEMENT TABS
    # =====================================

    view_tab, add_tab, edit_tab, verify_tab = st.tabs([

        "View Courses",

        "Add Course",

        "Edit Course",

        "Verify Eligibility"
    ])

    # =====================================
    # VIEW COURSES
    # =====================================

    with view_tab:

        st.subheader("University Programmes")

        col1, col2 = st.columns(2)

        with col1:

            search = st.text_input(
                "Search Courses",
                placeholder="Enter programme or university",
                key="admin_course_search"
            )

        with col2:

            verification_filter = st.selectbox(
                "Verification Status",
                [
                    "All Courses",
                    "Verified",
                    "Unverified"
                ]
            )

        filtered_courses = []

        for course in courses:

            searchable_text = (
                str(course.get("course") or "")
                + " "
                + str(course.get("college") or "")
                + " "
                + str(course.get("course_id") or "")
            ).lower()

            if search.lower().strip() not in searchable_text:

                continue

            if (
                verification_filter == "Verified"
                and not course.get("eligibility_verified")
            ):

                continue

            if (
                verification_filter == "Unverified"
                and course.get("eligibility_verified")
            ):

                continue

            filtered_courses.append(course)

        st.caption(
            f"Showing {len(filtered_courses)} "
            f"of {len(courses)} courses"
        )

        rows = []

        for course in filtered_courses:

            fee = course.get("annual_fee")

            rows.append({

                "Course ID": course["course_id"],

                "Programme": course["course"],

                "University": course["college"],

                "Duration": (
                    course.get("duration")
                    or "Not Available"
                ),

                "Annual Fee": (
                    f"INR {float(fee):,.2f}"
                    if fee is not None
                    else "Not Available"
                ),

                "Eligibility Status": (
                    "Verified"
                    if course.get("eligibility_verified")
                    else "Unverified"
                )
            })

        if rows:

            st.dataframe(
                pd.DataFrame(rows),
                hide_index=True,
                use_container_width=True
            )

            st.subheader("Programme Details")

            for course in filtered_courses:

                with st.expander(
                    f"{course['course']} | "
                    f"{course['course_id']}"
                ):

                    st.write(
                        "**University:**",
                        course["college"]
                    )

                    st.write(
                        "**Location:**",
                        course["location"]
                    )

                    st.write(
                        "**Eligibility:**",
                        course["eligibility"]
                    )

                    st.write(
                        "**Official Source:**",
                        course.get("source_url")
                    )

                    if course.get("eligibility_verified"):

                        st.success(
                            "Eligibility marked as verified."
                        )

                    else:

                        st.warning(
                            "Official confirmation required."
                        )

        else:

            st.info("No matching courses found.")

    # =====================================
    # ADD COURSE
    # =====================================

    with add_tab:

        st.subheader("Add New Programme")

        st.info(
            "Add programmes using official university "
            "information only."
        )

        with st.form("admin_add_course_form"):

            data = course_form_fields()

            confirmed = st.checkbox(
                "I confirm that the information entered "
                "is based on an official university source."
            )

            submitted = st.form_submit_button(
                "Add Course"
            )

            if submitted:

                if not confirmed:

                    st.warning(
                        "Please confirm the source information."
                    )

                else:

                    with st.spinner("Adding programme..."):

                        response = add_course(
                            client,
                            data
                        )

                    if response["success"]:

                        st.session_state.admin_course_success = (
                            response["message"]
                        )

                        st.rerun()

                    else:

                        st.error(response["message"])

    # =====================================
    # EDIT COURSE
    # =====================================

    with edit_tab:

        st.subheader("Edit Existing Programme")

        if not courses:

            st.info("No courses available to edit.")

        else:

            course_options = {

                f"{course['course']} | "
                f"{course['course_id']}": course

                for course in courses
            }

            selected = st.selectbox(
                "Select Programme to Edit",
                list(course_options.keys()),
                key="admin_edit_course_selection"
            )

            selected_course = course_options[selected]

            st.caption(
                f"Course ID: {selected_course['course_id']}"
            )

            st.warning(
                "Editing course information will reset "
                "its eligibility verification status."
            )

            with st.form(
                f"edit_course_{selected_course['course_id']}"
            ):

                data = course_form_fields(
                    selected_course
                )

                confirmed = st.checkbox(
                    "I confirm the updated information "
                    "is based on an official source."
                )

                submitted = st.form_submit_button(
                    "Save Changes"
                )

                if submitted:

                    if not confirmed:

                        st.warning(
                            "Please confirm the source information."
                        )

                    else:

                        with st.spinner(
                            "Updating programme..."
                        ):

                            response = update_course(
                                client,
                                selected_course["course_id"],
                                data
                            )

                        if response["success"]:

                            st.session_state.admin_course_success = (
                                response["message"]
                            )

                            st.rerun()

                        else:

                            st.error(response["message"])

    # =====================================
    # VERIFY ELIGIBILITY
    # =====================================

    with verify_tab:

        st.subheader("Eligibility Verification")

        st.info(
            "Review official university eligibility "
            "requirements before marking a course verified."
        )

        if not courses:

            st.info("No courses available.")

        else:

            course_options = {

                f"{course['course']} | "
                f"{course['course_id']}": course

                for course in courses
            }

            selected = st.selectbox(
                "Select Programme for Verification",
                list(course_options.keys()),
                key="admin_verify_course_selection"
            )

            course = course_options[selected]

            st.write(
                "**Programme:**",
                course["course"]
            )

            st.write(
                "**University:**",
                course["college"]
            )

            st.write(
                "**Current Eligibility Requirements:**"
            )

            st.info(course["eligibility"])

            st.write(
                "**Official Source:**",
                course.get("source_url")
            )

            if course.get("eligibility_verified"):

                st.success("Current Status: Verified")

            else:

                st.warning("Current Status: Unverified")

            with st.form(
                f"verify_course_{course['course_id']}"
            ):

                decision = st.radio(
                    "Verification Decision",
                    [
                        "Keep / Mark Unverified",
                        "Mark as Verified"
                    ]
                )

                confirmed = st.checkbox(
                    "I have checked the official source "
                    "and confirmed the eligibility requirements."
                )

                submitted = st.form_submit_button(
                    "Update Verification Status"
                )

                if submitted:

                    verified_status = (
                        decision == "Mark as Verified"
                    )

                    if verified_status and not confirmed:

                        st.warning(
                            "Official source confirmation "
                            "is required."
                        )

                    else:

                        response = update_course_verification(
                            client=client,
                            course_id=course["course_id"],
                            verified=verified_status,
                            source_confirmed=confirmed
                        )

                        if response["success"]:

                            st.session_state.admin_course_success = (
                                response["message"]
                            )

                            st.rerun()

                        else:

                            st.error(response["message"])

    st.divider()

    st.caption(
        "AdmitAssist Administration Portal | "
        "Independent Academic Project"
    )
