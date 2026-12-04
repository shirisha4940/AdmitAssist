
import streamlit as st
import pandas as pd

from utils.admin_applications import (
    get_admin_applications,
    get_application_statistics,
    filter_applications,
    get_admin_application_details,
    get_document_statistics
)

from utils.admin_users import get_all_users
from utils.courses import get_all_courses


# =====================================
# APPLICATION MANAGEMENT INTERFACE
# =====================================

def show_manage_applications(client, user):

    if user["role"] != "admin":

        st.error("Access denied.")
        return

    st.title("Manage Applications")

    st.write(
        "Monitor student applications, document "
        "verification and counsellor decisions."
    )

    # =====================================
    # RETRIEVE DATABASE RECORDS
    # =====================================

    with st.spinner("Loading applications..."):

        app_result = get_admin_applications(client)

        user_result = get_all_users(client)

        course_result = get_all_courses(client)

    for result in [
        app_result,
        user_result,
        course_result
    ]:

        if not result["success"]:

            st.error(
                result.get(
                    "message",
                    "Unable to retrieve records."
                )
            )

            return

    applications = app_result["data"]

    students = {

        account["id"]: account

        for account in user_result["data"]

        if account["role"] == "student"
    }

    courses = {

        course["course_id"]: course["course"]

        for course in course_result["data"]
    }

    # =====================================
    # APPLICATION STATISTICS
    # =====================================

    stats = get_application_statistics(
        applications
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Applications",
        stats["total"]
    )

    col2.metric(
        "Pending",
        stats["pending"]
    )

    col3.metric(
        "Under Review",
        stats["under_review"]
    )

    col4.metric(
        "Approved",
        stats["approved"]
    )

    col5.metric(
        "Rejected",
        stats["rejected"]
    )

    st.divider()

    # =====================================
    # APPLICATION STATUS CHART
    # =====================================

    st.subheader("Application Status Overview")

    if applications:

        chart_data = pd.DataFrame({

            "Status": [
                "Pending",
                "Under Review",
                "Approved",
                "Rejected"
            ],

            "Applications": [
                stats["pending"],
                stats["under_review"],
                stats["approved"],
                stats["rejected"]
            ]
        })

        st.bar_chart(
            chart_data,
            x="Status",
            y="Applications",
            color="#701F36"
        )

    else:

        st.info("No applications submitted yet.")
        return

    st.divider()

    # =====================================
    # SEARCH AND FILTER
    # =====================================

    st.subheader("Application Directory")

    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:

        search = st.text_input(
            "Search Applications",
            placeholder="Student, email, course or ID",
            key="admin_application_search"
        )

    with col2:

        status_filter = st.selectbox(
            "Application Status",
            [
                "All Statuses",
                "Pending",
                "Under Review",
                "Approved",
                "Rejected"
            ]
        )

    with col3:

        course_filter = st.selectbox(
            "Programme",
            ["All Courses"] + list(courses.keys()),
            format_func=lambda value: courses.get(
                value,
                value
            )
        )

    filtered = filter_applications(
        applications,
        students,
        courses,
        search,
        status_filter,
        course_filter
    )

    st.caption(
        f"Showing {len(filtered)} "
        f"of {len(applications)} applications"
    )

    rows = []

    for application in filtered:

        student = students.get(
            application["student_id"],
            {}
        )

        rows.append({

            "Application ID":
                application["application_id"],

            "Student":
                student.get(
                    "full_name",
                    "Unknown"
                ),

            "Programme":
                courses.get(
                    application["course_id"],
                    application["course_id"]
                ),

            "Percentage":
                application.get("percentage"),

            "Status":
                application["status"],

            "Submitted Date":
                str(
                    application.get("submitted_at")
                    or ""
                )[:10]
        })

    if not rows:

        st.info("No matching applications found.")
        return

    st.dataframe(
        pd.DataFrame(rows),
        hide_index=True,
        use_container_width=True
    )

    st.divider()

    # =====================================
    # SELECT APPLICATION
    # =====================================

    st.subheader("Detailed Application Information")

    options = {}

    for application in filtered:

        student = students.get(
            application["student_id"],
            {}
        )

        student_name = student.get(
            "full_name",
            "Unknown Student"
        )

        course_name = courses.get(
            application["course_id"],
            application["course_id"]
        )

        label = (
            f"{student_name} | "
            f"{course_name} | "
            f"{application['application_id']}"
        )

        options[label] = application["application_id"]

    selected = st.selectbox(
        "Select Application",
        list(options.keys()),
        key="admin_application_selection"
    )

    application_id = options[selected]

    with st.spinner("Loading application details..."):

        details = get_admin_application_details(
            client,
            application_id
        )

    if not details["success"]:

        st.error(
            details.get(
                "message",
                "Unable to load application details."
            )
        )

        return

    application = details["application"]

    student = details["student"]

    course = details["course"]

    documents = details["documents"]

    # =====================================
    # APPLICATION DETAIL TABS
    # =====================================

    student_tab, document_tab, review_tab = st.tabs([

        "Student & Application",

        "Document Verification",

        "Counsellor Reviews"
    ])

    # =====================================
    # STUDENT AND APPLICATION DETAILS
    # =====================================

    with student_tab:

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Student Information")

            st.write(
                "**Full Name:**",
                student.get("full_name")
            )

            st.write(
                "**Email:**",
                student.get("email")
            )

            st.write(
                "**Phone:**",
                student.get("phone")
                or "Not provided"
            )

            st.write(
                "**Qualification:**",
                application.get("qualification")
            )

            st.write(
                "**Percentage:**",
                f"{application.get('percentage')}%"
                if application.get("percentage")
                is not None
                else "Not provided"
            )

            st.write(
                "**Category:**",
                application.get("category")
            )

        with col2:

            st.subheader("Programme Information")

            st.write(
                "**University:**",
                course.get("college")
            )

            st.write(
                "**Programme:**",
                course.get("course")
            )

            st.write(
                "**Eligibility Requirements:**",
                course.get("eligibility")
            )

            if course.get("eligibility_verified"):

                st.success(
                    "Eligibility marked as verified."
                )

            else:

                st.warning(
                    "Eligibility requires official confirmation."
                )

        st.divider()

        st.subheader("Application Status")

        status = application["status"]

        if status == "Approved":

            st.success("Approved")

        elif status == "Rejected":

            st.error("Rejected")

        elif status == "Under Review":

            st.info("Under Review")

        else:

            st.warning("Pending")

        st.write("**Application ID:**")

        st.code(
            application["application_id"],
            language=None
        )

        st.write(
            "**Submitted Date:**",
            str(
                application.get("submitted_at")
                or ""
            )[:10]
        )

        st.write("**Counsellor Remarks:**")

        st.text(
            application.get("remarks")
            or "No remarks available."
        )

    # =====================================
    # DOCUMENT VERIFICATION MONITORING
    # =====================================

    with document_tab:

        st.subheader("Document Verification Overview")

        doc_stats = get_document_statistics(
            documents
        )

        col1, col2, col3, col4, col5 = st.columns(5)

        col1.metric(
            "Total Documents",
            doc_stats["total"]
        )

        col2.metric(
            "Verified",
            doc_stats["verified"]
        )

        col3.metric(
            "Pending",
            doc_stats["pending"]
        )

        col4.metric(
            "Rejected",
            doc_stats["rejected"]
        )

        col5.metric(
            "Needs Correction",
            doc_stats["needs_correction"]
        )

        if documents:

            progress = (
                doc_stats["verified"]
                / doc_stats["total"]
            )

            st.progress(progress)

            st.caption(
                f"{doc_stats['verified']} of "
                f"{doc_stats['total']} documents verified"
            )

        else:

            st.info(
                "No documents uploaded for this application."
            )

        for document in documents:

            with st.expander(
                f"{document['document_type']} | "
                f"{document['file_name']}"
            ):

                st.write(
                    "**Document Type:**",
                    document["document_type"]
                )

                st.write(
                    "**File Name:**",
                    document["file_name"]
                )

                st.write(
                    "**Uploaded Date:**",
                    str(
                        document.get("uploaded_at")
                        or ""
                    )[:10]
                )

                verification_status = (
                    document["verification_status"]
                )

                if verification_status == "Verified":

                    st.success("Verified")

                elif verification_status == "Rejected":

                    st.error("Rejected")

                else:

                    st.warning(verification_status)

                st.markdown("**Verification History**")

                history = details[
                    "verification_records"
                ].get(
                    document["document_id"],
                    {}
                )

                if not history.get("success"):

                    st.warning(
                        "Unable to retrieve verification history."
                    )

                elif not history.get("data"):

                    st.info(
                        "No verification records available."
                    )

                else:

                    for record in history["data"]:

                        with st.container(border=True):

                            st.write(
                                "**Result:**",
                                record.get("result")
                            )

                            st.write(
                                "**Verification Method:**",
                                record.get(
                                    "verification_method"
                                )
                            )

                            st.write(
                                "**Reviewed Date:**",
                                str(
                                    record.get("verified_at")
                                    or ""
                                )[:10]
                            )

                            confidence = record.get(
                                "confidence"
                            )

                            if confidence is not None:

                                st.write(
                                    "**Confidence:**",
                                    f"{confidence}%"
                                )

                            st.write("**Remarks:**")

                            st.text(
                                record.get("remarks")
                                or "No remarks"
                            )

        st.caption(
            "Administrators can monitor document records. "
            "Document review is performed by counsellors."
        )

    # =====================================
    # COUNSELLOR REVIEW HISTORY
    # =====================================

    with review_tab:

        st.subheader("Counsellor Review History")

        reviews = details["review_history"]

        user_names = {

            account["id"]: account["full_name"]

            for account in user_result["data"]
        }

        if not reviews:

            st.info(
                "No counsellor reviews available."
            )

        for review in reviews:

            with st.container(border=True):

                decision = review.get("decision")

                if decision == "Approved":

                    st.success(decision)

                elif decision == "Rejected":

                    st.error(decision)

                else:

                    st.warning(decision)

                st.write(
                    "**Reviewed By:**",
                    user_names.get(
                        review.get("counsellor_id"),
                        "Counsellor"
                    )
                )

                st.write(
                    "**Reviewed Date:**",
                    str(
                        review.get("reviewed_at")
                        or ""
                    )[:10]
                )

                st.write("**Feedback:**")

                st.text(
                    review.get("feedback")
                    or "No feedback available."
                )

    st.divider()

    st.info(
        "This is a read-only administration module. "
        "Application approval and document verification "
        "are handled by authorised counsellors."
    )

    st.caption(
        "AdmitAssist Administration Portal | "
        "Independent Academic Project"
    )
