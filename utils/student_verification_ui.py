
import streamlit as st

from utils.applications import get_student_applications
from utils.courses import get_all_courses
from utils.documents import get_application_documents
from utils.counsellor_documents import get_verification_history
from utils.counsellor import get_review_history


# =====================================
# DISPLAY VERIFICATION HISTORY
# =====================================

def display_verification_history(client, document_id):

    result = get_verification_history(
        client,
        document_id
    )

    if not result["success"]:

        st.error("Unable to retrieve verification history.")
        return

    if not result["data"]:

        st.info("No verification records available.")
        return

    for review in result["data"]:

        with st.container(border=True):

            st.write(
                "**Result:**",
                review.get("result")
            )

            st.write(
                "**Verification Method:**",
                review.get("verification_method")
            )

            st.markdown("**Remarks:**")

            st.text(
                review.get("remarks")
                or "No remarks available."
            )

            confidence = review.get("confidence")

            if confidence is not None:

                st.write(
                    "**AI Confidence:**",
                    f"{confidence}%"
                )

            st.caption(
                str(review.get("verified_at") or "")[:19]
                .replace("T", " ")
            )


# =====================================
# DISPLAY INDIVIDUAL DOCUMENT
# =====================================

def display_document(client, document):

    with st.container(border=True):

        st.subheader(document["document_type"])

        st.write(
            "**File Name:**",
            document["file_name"]
        )

        status = document["verification_status"]

        if document.get("is_superseded"):

            st.info("Superseded - Replaced Document")

            st.write(
                "**Previous Verification Status:**",
                status
            )

        elif status == "Verified":

            st.success("Verified")

        elif status == "Rejected":

            st.error("Rejected")

        elif status == "Needs Correction":

            st.warning("Needs Correction")

        else:

            st.info("Pending Verification")

        if document.get("replaces_document_id"):

            st.caption(
                "This document is a corrected replacement."
            )

        st.caption(
            "Uploaded: " +
            str(document.get("uploaded_at") or "")[:19]
            .replace("T", " ")
        )

        if (
            not document.get("is_superseded")
            and status in ["Rejected", "Needs Correction"]
        ):

            st.warning(
                "Visit Document Correction in the sidebar "
                "to upload a corrected document, if your "
                "application is still active."
            )

        with st.expander("View Verification History"):

            display_verification_history(
                client,
                document["document_id"]
            )


# =====================================
# STUDENT VERIFICATION RESULTS
# =====================================

def show_student_verification(client, user):

    if user["role"] != "student":

        st.error("Access denied.")
        return

    st.title("Verification Results")

    st.write(
        "Track document verification, counsellor "
        "feedback and application review history."
    )

    # RETRIEVE STUDENT APPLICATIONS

    result = get_student_applications(
        client,
        user["user_id"]
    )

    if not result["success"]:

        st.error(result["message"])
        return

    applications = result["data"]

    if not applications:

        st.info("You have not submitted any applications.")
        return

    # RETRIEVE COURSES

    course_result = get_all_courses(client)

    courses = {

        course["course_id"]: course["course"]

        for course in course_result.get("data", [])
    }

    options = {

        f"{courses.get(app['course_id'], app['course_id'])}"
        f" | {app['status']}"
        f" | {app['application_id']}": app

        for app in applications
    }

    selected = st.selectbox(
        "Select Application",
        list(options.keys())
    )

    application = options[selected]

    application_id = application["application_id"]

    st.divider()

    # APPLICATION INFORMATION

    st.subheader("Application Information")

    col1, col2 = st.columns(2)

    with col1:

        st.write(
            "**Programme:**",
            courses.get(
                application["course_id"],
                application["course_id"]
            )
        )

        st.write(
            "**Qualification:**",
            application.get("qualification")
        )

        st.write(
            "**Percentage:**",
            application.get("percentage")
        )

    with col2:

        st.write(
            "**Application ID:**",
            application_id
        )

        st.write(
            "**Category:**",
            application.get("category")
        )

        st.write(
            "**Application Status:**",
            application["status"]
        )

    if application["status"] == "Approved":

        st.success("Your application has been approved.")

    elif application["status"] == "Rejected":

        st.error("Your application has been rejected.")

    elif application["status"] == "Under Review":

        st.warning("Your application is under review.")

    else:

        st.info("Your application is pending.")

    if application.get("remarks"):

        st.markdown("**Counsellor Remarks:**")

        st.text(application["remarks"])

    st.divider()

    # =====================================
    # RETRIEVE DOCUMENTS
    # =====================================

    document_result = get_application_documents(
        client,
        application_id
    )

    if not document_result["success"]:

        st.error(document_result["message"])
        return

    documents = document_result["data"]

    active_documents = [

        doc for doc in documents

        if not doc.get("is_superseded", False)
    ]

    replaced_documents = [

        doc for doc in documents

        if doc.get("is_superseded", False)
    ]

    total = len(active_documents)

    verified = sum(
        doc["verification_status"] == "Verified"
        for doc in active_documents
    )

    pending = sum(
        doc["verification_status"] == "Pending"
        for doc in active_documents
    )

    rejected = sum(
        doc["verification_status"] == "Rejected"
        for doc in active_documents
    )

    correction = sum(
        doc["verification_status"] == "Needs Correction"
        for doc in active_documents
    )

    # =====================================
    # DOCUMENT VERIFICATION METRICS
    # =====================================

    st.subheader("Document Verification Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Active Documents", total)

    col2.metric("Verified", verified)

    col3.metric("Pending", pending)

    col1, col2, col3 = st.columns(3)

    col1.metric("Rejected", rejected)

    col2.metric("Needs Correction", correction)

    col3.metric(
        "Replaced Documents",
        len(replaced_documents)
    )

    progress = verified / total if total else 0

    st.progress(progress)

    st.caption(
        f"{verified} of {total} active documents verified."
    )

    if total and verified == total:

        st.success(
            "All active uploaded documents are verified. "
            "Final admission approval remains with "
            "the counsellor."
        )

    st.divider()

    # =====================================
    # DOCUMENT AND REVIEW TABS
    # =====================================

    active_tab, history_tab, review_tab = st.tabs([

        "Active Documents",

        "Replaced Documents",

        "Application Review History"
    ])

    # ACTIVE DOCUMENTS

    with active_tab:

        if not active_documents:

            st.info("No active documents uploaded.")

        else:

            for document in active_documents:

                display_document(
                    client,
                    document
                )

    # REPLACED DOCUMENT HISTORY

    with history_tab:

        st.write(
            "Previously replaced documents are preserved "
            "for historical reference and do not block "
            "final application approval."
        )

        if not replaced_documents:

            st.info("No documents have been replaced.")

        else:

            for document in replaced_documents:

                display_document(
                    client,
                    document
                )

    # APPLICATION REVIEW HISTORY

    with review_tab:

        review_result = get_review_history(
            client,
            application_id
        )

        if not review_result["success"]:

            st.error(
                "Unable to retrieve application reviews."
            )

        elif not review_result["data"]:

            st.info(
                "No counsellor reviews available yet."
            )

        else:

            for review in review_result["data"]:

                with st.container(border=True):

                    decision = review.get("decision")

                    if decision == "Approved":

                        st.success(decision)

                    elif decision == "Rejected":

                        st.error(decision)

                    else:

                        st.warning(
                            decision or "Review"
                        )

                    st.markdown("**Feedback:**")

                    st.text(
                        review.get("feedback")
                        or "No feedback available."
                    )

                    st.caption(
                        str(
                            review.get("reviewed_at") or ""
                        )[:19].replace("T", " ")
                    )

    st.divider()

    st.caption(
        "AdmitAssist | Independent Academic Project. "
        "AI-assisted document analysis does not "
        "guarantee document authenticity."
    )
