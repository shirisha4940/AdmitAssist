
import streamlit as st
from utils.courses import get_all_courses
from agents.eligibility_checker import eligibility_checker_agent


def show_eligibility_checker(client):

    st.title("Eligibility Checker")

    st.write(
        "Check your academic eligibility for programmes "
        "offered by Chanakya University."
    )

    st.divider()

    result = get_all_courses(client)

    if not result["success"]:
        st.error("Unable to load course information.")
        return

    courses = result["data"]

    if not courses:
        st.warning("No courses are currently available.")
        return

    course_options = {
        f'{course["course"]} ({course["course_id"]})': course
        for course in courses
    }

    selected_course = st.selectbox(
        "Select Your Preferred Programme",
        list(course_options.keys())
    )

    course = course_options[selected_course]

    with st.container(border=True):

        st.subheader("Programme Information")

        st.write("**Course:**", course["course"])

        st.write("**University:**", course["college"])

        st.write("**Location:**", course["location"])

        st.write(
            "**Eligibility Requirements:**",
            course["eligibility"]
        )

        if course.get("eligibility_verified"):
            st.success("Eligibility requirements verified.")

        else:
            st.warning(
                "These requirements need university confirmation."
            )

    st.subheader("Enter Your Academic Details")

    with st.form("eligibility_form"):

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
                placeholder="Enter your percentage"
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

        check_button = st.form_submit_button(
            "Check Eligibility"
        )

    if check_button:

        if qualification == "Select Qualification":

            st.warning("Please select your qualification.")
            return

        if stream == "Select Stream":

            st.warning("Please select your academic stream.")
            return

        if percentage is None:

            st.warning("Please enter your percentage.")
            return

        with st.spinner("Checking eligibility..."):

            assessment = eligibility_checker_agent(
                course=course,
                qualification=f"{qualification} - {stream}",
                percentage=percentage,
                category=category
            )

        st.divider()

        st.subheader("Eligibility Assessment Result")

        with st.container(border=True):

            status = assessment["status"]

            if status == "Eligible":

                st.success(status)

            elif status == "Not Eligible":

                st.error(status)

            elif status == "Invalid Input":

                st.error(status)

            else:

                st.warning(status)

            col1, col2 = st.columns(2)

            with col1:

                st.write("**Selected Course:**", course["course"])

                st.write("**Qualification:**", qualification)

                st.write("**Academic Stream:**", stream)

            with col2:

                st.write(
                    "**Percentage:**",
                    f"{percentage:.2f}%"
                )

                st.write("**Category:**", category)

                st.write(
                    "**Processed By:**",
                    assessment["agent_name"]
                )

            st.divider()

            st.write("**Assessment Explanation**")

            st.write(assessment["message"])

            if assessment["requires_human_review"]:

                st.info(
                    "Human counsellor review is required "
                    "before confirming admission eligibility."
                )

    st.divider()

    st.caption(
        "This assessment is for academic guidance only. "
        "Final admission eligibility must be confirmed "
        "by the university."
    )
