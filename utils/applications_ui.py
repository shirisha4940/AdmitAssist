
import streamlit as st
from utils.courses import get_all_courses
from utils.applications import (
    submit_application,
    get_student_applications
)


def show_application_form(client, user):

    st.title("Submit Admission Application")

    st.write(
        "Complete the application form to apply "
        "for your preferred academic programme."
    )

    st.divider()

    # STUDENT INFORMATION

    with st.container(border=True):

        st.subheader("Student Information")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Full Name**")
            st.write(user["full_name"])

        with col2:
            st.write("**Email Address**")
            st.write(user["email"])

    # LOAD COURSES

    result = get_all_courses(client)

    if not result["success"]:
        st.error("Unable to load available programmes.")
        return

    courses = result["data"]

    if not courses:
        st.warning("No programmes are currently available.")
        return

    course_options = {
        f'{course["course"]} ({course["course_id"]})': course
        for course in courses
    }

    st.subheader("Programme Selection")

    selected_course = st.selectbox(
        "Select Preferred Programme",
        list(course_options.keys())
    )

    course = course_options[selected_course]

    with st.container(border=True):

        st.write("**University:**", course["college"])

        st.write("**Programme:**", course["course"])

        st.write("**Location:**", course["location"])

        st.write(
            "**Eligibility Requirements:**",
            course["eligibility"]
        )

        if not course.get("eligibility_verified"):

            st.warning(
                "Eligibility requirements need "
                "university confirmation."
            )

    # CHECK EXISTING APPLICATIONS

    existing = get_student_applications(
        client,
        user["user_id"]
    )

    if not existing["success"]:

        st.error(
            "Unable to check existing applications. "
            "Please try again."
        )

        return

    duplicate = any(
        application["course_id"] == course["course_id"]
        and application["status"] != "Rejected"
        for application in existing["data"]
    )

    if duplicate:

        st.info(
            "You already have an application "
            "for this programme."
        )

        return

    # APPLICATION FORM

    st.subheader("Academic Information")

    with st.form("admission_application_form"):

        col1, col2 = st.columns(2)

        with col1:

            qualification = st.selectbox(
                "Highest Qualification",
                [
                    "Select Qualification",
                    "12th Standard / PUC",
                    "Diploma",
                    "Undergraduate Degree",
                    "Other"
                ]
            )

            stream = st.selectbox(
                "Academic Stream",
                [
                    "Select Stream",
                    "Science",
                    "Commerce",
                    "Arts",
                    "Vocational",
                    "Other"
                ]
            )

        with col2:

            percentage = st.number_input(
                "Aggregate Percentage",
                min_value=0.0,
                max_value=100.0,
                value=None,
                step=0.1,
                placeholder="Enter percentage"
            )

            category = st.selectbox(
                "Admission Category",
                [
                    "General",
                    "OBC",
                    "SC",
                    "ST",
                    "EWS",
                    "PwD",
                    "Prefer not to disclose"
                ]
            )

        st.divider()

        st.subheader("Declaration")

        declaration = st.checkbox(
            "I confirm that the information "
            "provided is accurate."
        )

        academic_consent = st.checkbox(
            "I understand that AdmitAssist is an "
            "academic project and submitting this form "
            "does not constitute an official university "
            "admission application."
        )

        submit_button = st.form_submit_button(
            "Submit Application"
        )

    # VALIDATE AND SUBMIT

    if submit_button:

        if qualification == "Select Qualification":

            st.warning(
                "Please select your qualification."
            )

            return

        if stream == "Select Stream":

            st.warning(
                "Please select your academic stream."
            )

            return

        if percentage is None:

            st.warning(
                "Please enter your aggregate percentage."
            )

            return

        if not declaration or not academic_consent:

            st.warning(
                "Please accept both declarations."
            )

            return

        with st.spinner("Submitting your application..."):

            response = submit_application(
                client=client,
                student_id=user["user_id"],
                course_id=course["course_id"],
                qualification=f"{qualification} - {stream}",
                percentage=percentage,
                category=category
            )

        if response["success"]:

            application = response["data"]

            st.success(
                "Application submitted successfully!"
            )

            st.balloons()

            with st.container(border=True):

                st.subheader("Application Confirmation")

                st.write("**Application ID**")

                st.code(
                    application["application_id"],
                    language=None
                )

                st.write(
                    "**Student Name:**",
                    user["full_name"]
                )

                st.write(
                    "**Programme:**",
                    course["course"]
                )

                st.write(
                    "**University:**",
                    course["college"]
                )

                st.write(
                    "**Percentage:**",
                    f"{percentage:.2f}%"
                )

                st.write(
                    "**Application Status:**",
                    application.get("status", "Pending")
                )

                st.info(
                    "Your application has been saved. "
                    "Document submission and counsellor "
                    "review are the next stages."
                )

        else:

            st.error(
                "Application submission could not "
                "be completed. Please try again."
            )

    st.divider()

    st.caption(
        "AdmitAssist is an independent academic project, "
        "not an official university admission portal."
    )
