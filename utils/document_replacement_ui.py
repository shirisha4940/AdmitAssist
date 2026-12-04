
import streamlit as st

from utils.applications import get_student_applications
from utils.courses import get_all_courses

from utils.document_replacement import (
    get_replaceable_documents,
    replace_document
)

from utils.counsellor_documents import (
    get_verification_history
)


# =====================================
# STUDENT DOCUMENT REPLACEMENT UI
# =====================================

def show_document_replacement(client, user):

    if user["role"] != "student":

        st.error("Access denied.")
        return

    st.title("Document Correction")

    st.write(
        "Upload corrected documents requested "
        "by your admission counsellor."
    )

    if st.session_state.get("replacement_success"):

        st.success(
            st.session_state.pop("replacement_success")
        )

    # =====================================
    # RETRIEVE APPLICATIONS
    # =====================================

    result = get_student_applications(
        client,
        user["user_id"]
    )

    if not result["success"]:

        st.error(result["message"])
        return

    applications = [

        application

        for application in result["data"]

        if application["status"] in [
            "Pending",
            "Under Review"
        ]
    ]

    if not applications:

        st.info(
            "You have no active applications "
            "requiring document correction."
        )

        return

    # =====================================
    # RETRIEVE COURSE INFORMATION
    # =====================================

    course_result = get_all_courses(client)

    courses = {

        course["course_id"]: course["course"]

        for course in course_result.get("data", [])
    }

    application_options = {

        f"{courses.get(app['course_id'], app['course_id'])}"
        f" | {app['status']}"
        f" | {app['application_id']}": app

        for app in applications
    }

    selected_application = st.selectbox(

        "Select Application",

        list(application_options.keys())
    )

    application = application_options[
        selected_application
    ]

    application_id = application["application_id"]

    st.divider()

    # =====================================
    # RETRIEVE REPLACEABLE DOCUMENTS
    # =====================================

    document_result = get_replaceable_documents(
        client,
        application_id
    )

    if not document_result["success"]:

        st.error(document_result["message"])
        return

    documents = document_result["data"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Correction Required",
        len(documents)
    )

    col2.metric(
        "Rejected Documents",
        sum(
            doc["verification_status"] == "Rejected"
            for doc in documents
        )
    )

    col3.metric(
        "Needs Correction",
        sum(
            doc["verification_status"] == "Needs Correction"
            for doc in documents
        )
    )

    if not documents:

        st.success(
            "No active documents require correction "
            "for this application."
        )

        return

    st.divider()

    # =====================================
    # SELECT DOCUMENT
    # =====================================

    document_options = {

        f"{doc['document_type']}"
        f" | {doc['file_name']}"
        f" | {doc['document_id']}": doc

        for doc in documents
    }

    selected_document = st.selectbox(

        "Select Document to Replace",

        list(document_options.keys())
    )

    document = document_options[selected_document]

    document_id = document["document_id"]

    with st.container(border=True):

        st.subheader("Original Document")

        st.write(
            "**Document Type:**",
            document["document_type"]
        )

        st.write(
            "**File Name:**",
            document["file_name"]
        )

        st.warning(
            f"Verification Status: "
            f"{document['verification_status']}"
        )

        # COUNSELLOR FEEDBACK

        history = get_verification_history(
            client,
            document_id
        )

        if history["success"] and history["data"]:

            latest_review = history["data"][0]

            st.markdown("**Counsellor Feedback**")

            st.text(
                latest_review.get("remarks")
                or "No remarks available."
            )

        else:

            st.info(
                "Verification feedback is unavailable."
            )

    # =====================================
    # REPLACEMENT UPLOAD FORM
    # =====================================

    st.subheader("Upload Corrected Document")

    st.info(
        "Your previous document and verification "
        "history will be preserved. The replacement "
        "will require fresh counsellor verification."
    )

    with st.form(
        key=f"replacement_form_{document_id}"
    ):

        uploaded_file = st.file_uploader(

            "Choose Corrected Document",

            type=["pdf", "jpg", "jpeg", "png"],

            help="Maximum file size: 5 MB"
        )

        confirmed = st.checkbox(
            "I confirm that this is the corrected "
            "version of the selected document."
        )

        submitted = st.form_submit_button(
            "Submit Replacement",
            use_container_width=True
        )

        if submitted:

            if uploaded_file is None:

                st.error("Please select a file.")

            elif not confirmed:

                st.error(
                    "Please confirm the declaration."
                )

            else:

                with st.spinner(
                    "Uploading corrected document..."
                ):

                    replacement = replace_document(

                        client=client,

                        student_id=user["user_id"],

                        old_document_id=document_id,

                        file_name=uploaded_file.name,

                        file_data=uploaded_file.getvalue()
                    )

                if replacement["success"]:

                    st.session_state[
                        "replacement_success"
                    ] = replacement["message"]

                    st.rerun()

                else:

                    st.error(replacement["message"])

    st.divider()

    st.caption(
        "AdmitAssist | Independent Academic Project. "
        "Use fictional sample documents for testing."
    )
