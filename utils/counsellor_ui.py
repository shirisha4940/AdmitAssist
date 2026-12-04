
import streamlit as st
import pandas as pd

from utils.counsellor import (
    get_all_applications,
    get_application_information,
    get_counsellor_summary,
    submit_application_review,
    get_review_history
)

from utils.courses import get_all_courses


def show_review_applications(client, user):

    # ROLE VALIDATION

    if user["role"] != "counsellor":

        st.error("Access denied.")
        return

    st.title("Review Applications")

    st.write(
        "Review student admission applications "
        "and provide admission decisions."
    )

    if "review_success" in st.session_state:

        st.success(
            st.session_state.pop("review_success")
        )

    # APPLICATION SUMMARY

    summary = get_counsellor_summary(client)

    if not summary["success"]:

        st.error(summary["message"])
        return

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total", summary["total"])
    col2.metric("Pending", summary["pending"])
    col3.metric("Under Review", summary["under_review"])
    col4.metric("Approved", summary["approved"])
    col5.metric("Rejected", summary["rejected"])

    st.divider()

    # RETRIEVE APPLICATIONS

    result = get_all_applications(client)

    if not result["success"]:

        st.error(result["message"])
        return

    applications = result["data"]

    if not applications:

        st.info("No applications have been submitted.")
        return

    # RETRIEVE COURSE NAMES

    course_result = get_all_courses(client)

    course_names = {}

    if course_result["success"]:

        course_names = {
            course["course_id"]: course["course"]
            for course in course_result["data"]
        }

    # SEARCH AND FILTER

    st.subheader("Student Applications")

    col1, col2 = st.columns([2, 1])

    with col1:

        search = st.text_input(
            "Search Applications",
            placeholder="Search by course or application ID"
        )

    with col2:

        status_filter = st.selectbox(
            "Filter by Status",
            [
                "All",
                "Pending",
                "Under Review",
                "Approved",
                "Rejected"
            ]
        )

    filtered_applications = []

    for application in applications:

        course_name = course_names.get(
            application["course_id"],
            application["course_id"]
        )

        searchable_text = (
            course_name + " " +
            application["application_id"]
        ).lower()

        matches_search = (
            search.strip().lower() in searchable_text
        )

        matches_status = (
            status_filter == "All"
            or application["status"] == status_filter
        )

        if matches_search and matches_status:

            filtered_applications.append(application)

    if not filtered_applications:

        st.warning("No matching applications found.")
        return

    # APPLICATION TABLE

    table_data = []

    for application in filtered_applications:

        table_data.append({

            "Application ID":
                application["application_id"],

            "Programme":
                course_names.get(
                    application["course_id"],
                    application["course_id"]
                ),

            "Qualification":
                application["qualification"],

            "Percentage":
                application["percentage"],

            "Status":
                application["status"],

            "Submitted On":
                str(application["submitted_at"])[:10]
        })

    st.dataframe(
        pd.DataFrame(table_data),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # SELECT APPLICATION

    st.subheader("Select Application for Review")

    application_options = {}

    for application in filtered_applications:

        course_name = course_names.get(
            application["course_id"],
            application["course_id"]
        )

        label = (
            f"{course_name} | "
            f"{application['status']} | "
            f"{application['application_id']}"
        )

        application_options[label] = (
            application["application_id"]
        )

    selected_application = st.selectbox(
        "Choose Application",
        list(application_options.keys())
    )

    application_id = application_options[
        selected_application
    ]

    # RETRIEVE COMPLETE DETAILS

    details = get_application_information(
        client,
        application_id
    )

    if not details["success"]:

        st.error(details["message"])
        return

    application = details["application"]

    student = details.get("student") or {}

    course = details.get("course") or {}

    # STUDENT INFORMATION

    st.subheader("Student Information")

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:

            st.write(
                "**Full Name:**",
                student.get("full_name", "Unavailable")
            )

            st.write(
                "**Email:**",
                student.get("email", "Unavailable")
            )

            st.write(
                "**Phone:**",
                student.get("phone") or "Not provided"
            )

        with col2:

            st.write(
                "**Qualification:**",
                application["qualification"]
            )

            st.write(
                "**Percentage:**",
                f"{application['percentage']}%"
            )

            st.write(
                "**Category:**",
                application["category"]
            )

    # PROGRAMME INFORMATION

    st.subheader("Programme Information")

    with st.container(border=True):

        st.write(
            "**Programme:**",
            course.get(
                "course",
                application["course_id"]
            )
        )

        st.write(
            "**University:**",
            course.get("college", "Unavailable")
        )

        st.write(
            "**Eligibility Requirements:**",
            course.get("eligibility", "Unavailable")
        )

        if not course.get("eligibility_verified"):

            st.warning(
                "Programme eligibility requirements "
                "need official confirmation."
            )

        st.write(
            "**Application ID:**",
            application_id
        )

        st.write(
            "**Current Status:**",
            application["status"]
        )

        st.write(
            "**Previous Remarks:**",
            application.get("remarks") or "No remarks"
        )

    # HUMAN COUNSELLOR REVIEW

    st.divider()

    st.subheader("Human Counsellor Review")

    if application["status"] in [
        "Approved",
        "Rejected"
    ]:

        st.info(
            "This application has already been finalised."
        )

    else:

        st.warning(
            "Review decisions belong to the AdmitAssist "
            "academic project and are not official "
            "university admission decisions."
        )

        with st.form(
            f"review_form_{application_id}"
        ):

            decision = st.radio(
                "Review Decision",
                [
                    "Needs Correction",
                    "Approved",
                    "Rejected"
                ]
            )

            feedback = st.text_area(
                "Counsellor Feedback",
                placeholder=(
                    "Explain your decision and provide "
                    "guidance to the student."
                ),
                max_chars=2000
            )

            confirmed = st.checkbox(
                "I confirm that I have reviewed "
                "the available application information."
            )

            submitted = st.form_submit_button(
                "Submit Review"
            )

        if submitted:

            if not feedback.strip():

                st.warning(
                    "Please enter review feedback."
                )

            elif not confirmed:

                st.warning(
                    "Please confirm your review."
                )

            else:

                with st.spinner(
                    "Saving review decision..."
                ):

                    review_result = (
                        submit_application_review(
                            client,
                            application_id,
                            decision,
                            feedback
                        )
                    )

                if review_result["success"]:

                    st.session_state.review_success = (
                        review_result["message"]
                    )

                    st.rerun()

                else:

                    st.error(
                        review_result["message"]
                    )

    # REVIEW HISTORY

    st.divider()

    st.subheader("Application Review History")

    history_result = get_review_history(
        client,
        application_id
    )

    if not history_result["success"]:

        st.error(history_result["message"])

    elif not history_result["data"]:

        st.info(
            "No review history is available."
        )

    else:

        for review in history_result["data"]:

            with st.container(border=True):

                st.write(
                    "**Decision:**",
                    review["decision"]
                )

                st.write(
                    "**Feedback:**",
                    review["feedback"]
                )

                st.caption(
                    "Reviewed On: " +
                    str(review["reviewed_at"])[:10]
                )

    st.caption(
        "AdmitAssist | Human-in-the-Loop "
        "Admissions Review System"
    )
