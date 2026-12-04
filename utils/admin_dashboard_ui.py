
import streamlit as st
import pandas as pd

from utils.admin import (
    get_admin_summary,
    get_recent_applications,
    get_recent_enquiries
)

from utils.courses import get_all_courses


# =====================================
# KPI CARD
# =====================================

def metric_card(label, value):

    st.markdown(
        f'<div style="'
        f'background-color:#FFFFFF;'
        f'border-radius:12px;'
        f'border-top:4px solid #C49A50;'
        f'border-left:1px solid #E8DFD1;'
        f'border-right:1px solid #E8DFD1;'
        f'border-bottom:1px solid #E8DFD1;'
        f'padding:22px;'
        f'margin-bottom:15px;">'
        f'<div style="color:#555555;'
        f'font-size:15px;">{label}</div>'
        f'<div style="color:#701F36;'
        f'font-size:32px;'
        f'font-weight:bold;">{value}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


# =====================================
# CHART FUNCTION
# =====================================

def show_status_chart(labels, values):

    chart_data = pd.DataFrame({
        "Status": labels,
        "Count": values
    })

    if sum(values) == 0:

        st.info("No records available yet.")

    else:

        st.bar_chart(
            chart_data,
            x="Status",
            y="Count",
            color="#701F36",
            use_container_width=True
        )


# =====================================
# ADMIN DASHBOARD
# =====================================

def show_admin_dashboard(client, user):

    if user["role"] != "admin":

        st.error("Access denied.")
        return

    st.title("Administrator Dashboard")

    st.caption(
        "AdmitAssist | Administration and Analytics"
    )

    st.write(
        "Monitor admission activities, users, "
        "documents, enquiries and AI system performance."
    )

    st.button(
        "Refresh Dashboard",
        key="refresh_admin_dashboard"
    )

    with st.spinner("Loading dashboard statistics..."):

        summary = get_admin_summary(client)

    if not summary["success"]:

        st.error(
            "Unable to load dashboard statistics."
        )

        st.error(summary["message"])

        return

    # =====================================
    # SYSTEM OVERVIEW
    # =====================================

    st.subheader("System Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        metric_card(
            "Total Users",
            summary["total_users"]
        )

    with col2:

        metric_card(
            "Total Students",
            summary["total_students"]
        )

    with col3:

        metric_card(
            "Counsellors",
            summary["total_counsellors"]
        )

    with col4:

        metric_card(
            "Total Courses",
            summary["total_courses"]
        )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        metric_card(
            "Applications",
            summary["total_applications"]
        )

    with col2:

        metric_card(
            "Approved Applications",
            summary["approved_applications"]
        )

    with col3:

        metric_card(
            "Uploaded Documents",
            summary["total_documents"]
        )

    with col4:

        metric_card(
            "Student Enquiries",
            summary["total_enquiries"]
        )

    st.divider()

    # =====================================
    # APPLICATION ANALYTICS
    # =====================================

    st.subheader("Admission Analytics")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Application Status**")

        show_status_chart(
            [
                "Pending",
                "Under Review",
                "Approved",
                "Rejected"
            ],
            [
                summary["pending_applications"],
                summary["under_review_applications"],
                summary["approved_applications"],
                summary["rejected_applications"]
            ]
        )

    with col2:

        st.markdown("**User Distribution**")

        show_status_chart(
            [
                "Students",
                "Counsellors",
                "Administrators"
            ],
            [
                summary["total_students"],
                summary["total_counsellors"],
                summary["total_admins"]
            ]
        )

    total = summary["total_applications"]

    approved = summary["approved_applications"]

    approval_rate = (
        approved / total * 100
        if total > 0
        else 0
    )

    st.metric(
        "Application Approval Rate",
        f"{approval_rate:.1f}%"
    )

    st.progress(
        min(approval_rate / 100, 1.0)
    )

    st.divider()

    # =====================================
    # DOCUMENT VERIFICATION
    # =====================================

    st.subheader("Document Verification Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        metric_card(
            "Verified",
            summary["verified_documents"]
        )

    with col2:

        metric_card(
            "Pending",
            summary["pending_documents"]
        )

    with col3:

        metric_card(
            "Rejected",
            summary["rejected_documents"]
        )

    with col4:

        metric_card(
            "Needs Correction",
            summary["correction_documents"]
        )

    show_status_chart(
        [
            "Verified",
            "Pending",
            "Rejected",
            "Needs Correction"
        ],
        [
            summary["verified_documents"],
            summary["pending_documents"],
            summary["rejected_documents"],
            summary["correction_documents"]
        ]
    )

    st.divider()

    # =====================================
    # ENQUIRY MONITORING
    # =====================================

    st.subheader("Student Enquiry Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        metric_card(
            "Open Enquiries",
            summary["open_enquiries"]
        )

    with col2:

        metric_card(
            "In Progress",
            summary["in_progress_enquiries"]
        )

    with col3:

        metric_card(
            "Resolved",
            summary["resolved_enquiries"]
        )

    with col4:

        metric_card(
            "AI Escalations",
            summary["ai_escalations"]
        )

    show_status_chart(
        [
            "Open",
            "In Progress",
            "Resolved"
        ],
        [
            summary["open_enquiries"],
            summary["in_progress_enquiries"],
            summary["resolved_enquiries"]
        ]
    )

    st.divider()

    # =====================================
    # AI SYSTEM OVERVIEW
    # =====================================

    st.subheader("AI System Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        metric_card(
            "Configured AI Agents",
            summary["total_agents"]
        )

    with col2:

        metric_card(
            "Recorded AI Executions",
            summary["total_agent_logs"]
        )

    with col3:

        metric_card(
            "Admission FAQs",
            summary["total_faqs"]
        )

    with col4:

        metric_card(
            "Counsellor Reviews",
            summary["total_reviews"]
        )

    if summary["total_agent_logs"] == 0:

        st.info(
            "No AI execution logs have been recorded yet."
        )

    with st.expander("View Configured AI Agents"):

        agents = [

            "Supervisor Agent",

            "Course Counselling Agent",

            "Eligibility Checker Agent",

            "Document Verification Agent",

            "Application Tracking Agent",

            "Admission FAQ Agent",

            "Verification Agent"
        ]

        for index, agent in enumerate(
            agents,
            start=1
        ):

            st.write(f"{index}. {agent}")

        st.caption(
            "These are configured agents. "
            "This list does not indicate live service health."
        )

    st.divider()

    # =====================================
    # COURSE DATA QUALITY
    # =====================================

    st.subheader("Course Information Quality")

    total_courses = summary["total_courses"]

    verified_courses = summary["verified_courses"]

    unverified_courses = max(
        total_courses - verified_courses,
        0
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        metric_card(
            "Total Courses",
            total_courses
        )

    with col2:

        metric_card(
            "Verified Eligibility",
            verified_courses
        )

    with col3:

        metric_card(
            "Requires Verification",
            unverified_courses
        )

    if unverified_courses > 0:

        st.warning(
            "Some course eligibility requirements "
            "still require official confirmation."
        )

    st.divider()

    # =====================================
    # RECENT APPLICATIONS
    # =====================================

    st.subheader("Recent Applications")

    application_result = get_recent_applications(
        client,
        limit=5
    )

    course_result = get_all_courses(client)

    courses = {}

    if course_result["success"]:

        courses = {
            course["course_id"]: course["course"]
            for course in course_result["data"]
        }

    if not application_result["success"]:

        st.error("Unable to retrieve applications.")

    elif not application_result["data"]:

        st.info("No applications available.")

    else:

        application_rows = []

        for application in application_result["data"]:

            application_rows.append({

                "Application ID": (
                    application["application_id"]
                ),

                "Programme": courses.get(
                    application["course_id"],
                    application["course_id"]
                ),

                "Percentage": application.get(
                    "percentage"
                ),

                "Status": application["status"],

                "Submitted Date": str(
                    application.get("submitted_at") or ""
                )[:10]
            })

        st.dataframe(
            pd.DataFrame(application_rows),
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # =====================================
    # RECENT ENQUIRIES
    # =====================================

    st.subheader("Recent Student Enquiries")

    enquiry_result = get_recent_enquiries(
        client,
        limit=5
    )

    if not enquiry_result["success"]:

        st.error("Unable to retrieve enquiries.")

    elif not enquiry_result["data"]:

        st.info("No enquiries available.")

    else:

        enquiry_rows = []

        for enquiry in enquiry_result["data"]:

            enquiry_rows.append({

                "Subject": enquiry["subject"],

                "Category": enquiry["category"],

                "Status": enquiry["status"],

                "Created Date": str(
                    enquiry.get("created_at") or ""
                )[:10]
            })

        st.dataframe(
            pd.DataFrame(enquiry_rows),
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    st.caption(
        "AdmitAssist Administration Portal | "
        "Independent Academic Project"
    )
