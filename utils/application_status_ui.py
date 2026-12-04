
import streamlit as st
from datetime import datetime
from utils.applications import get_student_applications
from utils.courses import get_all_courses


def format_date(value):

    if not value:
        return "Not available"

    try:
        return datetime.fromisoformat(
            value.replace("Z", "+00:00")
        ).strftime("%d %b %Y")

    except (ValueError, TypeError):
        return str(value)


def show_application_status(client, user):

    st.title("Application Status")

    st.write(
        "Track your submitted admission applications "
        "and review their current progress."
    )

    st.divider()

    result = get_student_applications(
        client,
        user["user_id"]
    )

    if not result["success"]:
        st.error("Unable to load your applications.")
        return

    applications = result["data"]

    # SUMMARY METRICS

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Applications",
        len(applications)
    )

    col2.metric(
        "Pending",
        sum(a["status"] == "Pending" for a in applications)
    )

    col3.metric(
        "Under Review",
        sum(a["status"] == "Under Review" for a in applications)
    )

    col4.metric(
        "Approved",
        sum(a["status"] == "Approved" for a in applications)
    )

    col5.metric(
        "Rejected",
        sum(a["status"] == "Rejected" for a in applications)
    )

    st.divider()

    if not applications:

        st.info(
            "You have not submitted any applications yet. "
            "Visit Submit Application to get started."
        )

        return

    # LOAD COURSE INFORMATION

    course_result = get_all_courses(client)

    courses = {}

    if course_result["success"]:

        courses = {
            course["course_id"]: course
            for course in course_result["data"]
        }

    # FILTER APPLICATIONS

    status_filter = st.selectbox(
        "Filter by Application Status",
        [
            "All Applications",
            "Pending",
            "Under Review",
            "Approved",
            "Rejected"
        ]
    )

    filtered = [
        application
        for application in applications
        if status_filter == "All Applications"
        or application["status"] == status_filter
    ]

    st.subheader("Your Applications")

    if not filtered:
        st.info("No matching applications found.")
        return

    # APPLICATION DETAILS

    for application in filtered:

        course = courses.get(
            application["course_id"],
            {}
        )

        status = application["status"]

        with st.container(border=True):

            st.subheader(
                course.get(
                    "course",
                    application["course_id"]
                )
            )

            st.caption(
                course.get(
                    "college",
                    "University information unavailable"
                )
            )

            if status == "Pending":
                st.warning("Status: Pending")

            elif status == "Under Review":
                st.info("Status: Under Review")

            elif status == "Approved":
                st.success("Status: Approved")

            elif status == "Rejected":
                st.error("Status: Rejected")

            else:
                st.write("Status:", status)

            st.write("**Application ID**")

            st.code(
                application["application_id"],
                language=None
            )

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    "**Student Name:**",
                    user["full_name"]
                )

                st.write(
                    "**Qualification:**",
                    application.get("qualification")
                    or "Not available"
                )

                percentage = application.get("percentage")

                st.write(
                    "**Percentage:**",
                    f"{float(percentage):.2f}%"
                    if percentage is not None
                    else "Not available"
                )

            with col2:

                st.write(
                    "**Course ID:**",
                    application["course_id"]
                )

                st.write(
                    "**Category:**",
                    application.get("category")
                    or "Not available"
                )

                st.write(
                    "**Submitted On:**",
                    format_date(
                        application.get("submitted_at")
                    )
                )

            st.divider()

            st.write("**Application Progress**")

            if status == "Pending":

                st.progress(33)

                st.caption(
                    "Application submitted. Awaiting review."
                )

            elif status == "Under Review":

                st.progress(66)

                st.caption(
                    "Application is being reviewed."
                )

            elif status in ["Approved", "Rejected"]:

                st.progress(100)

                st.caption(
                    "Application review completed."
                )

            st.write("**Counsellor Remarks**")

            st.write(
                application.get("remarks")
                or "No remarks available yet."
            )

            if status == "Pending":

                st.info(
                    "Supporting documents and counsellor "
                    "review are required for further processing."
                )

    st.divider()

    st.caption(
        "Application statuses are for this academic project "
        "and do not represent official university decisions."
    )
