
import streamlit as st

from utils.applications import get_student_applications
from utils.courses import get_all_courses

from utils.documents import (
    upload_document,
    get_application_documents,
    download_document,
    DOCUMENT_TYPES
)


def show_document_upload(client, user):

    st.title("Upload Documents")

    st.write(
        "Upload supporting academic documents "
        "for your admission application."
    )

    st.divider()

    # LOAD STUDENT APPLICATIONS

    result = get_student_applications(
        client,
        user["user_id"]
    )

    if not result["success"]:

        st.error("Unable to load your applications.")
        return

    applications = result["data"]

    if not applications:

        st.info(
            "Please submit an admission application "
            "before uploading documents."
        )

        return

    # LOAD COURSE INFORMATION

    course_result = get_all_courses(client)

    courses = {}

    if course_result["success"]:

        courses = {
            course["course_id"]: course["course"]
            for course in course_result["data"]
        }

    application_options = {}

    for application in applications:

        course_name = courses.get(
            application["course_id"],
            application["course_id"]
        )

        label = (
            f"{course_name} | "
            f"{application['status']} | "
            f"{application['application_id']}"
        )

        application_options[label] = application

    # SELECT APPLICATION

    st.subheader("Select Application")

    selected = st.selectbox(
        "Choose your admission application",
        list(application_options.keys())
    )

    application = application_options[selected]

    application_id = application["application_id"]

    course_name = courses.get(
        application["course_id"],
        application["course_id"]
    )

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Student Name:**")
            st.write(user["full_name"])

            st.write("**Programme:**")
            st.write(course_name)

        with col2:

            st.write("**Application Status:**")
            st.write(application["status"])

            st.write("**Application ID:**")
            st.code(application_id, language=None)

    # DOCUMENT UPLOAD FORM

    st.subheader("Upload Supporting Document")

    if application["status"] in [
        "Pending",
        "Under Review"
    ]:

        with st.form(
            "document_upload_form",
            clear_on_submit=True
        ):

            document_type = st.selectbox(
                "Document Type",
                DOCUMENT_TYPES
            )

            uploaded_file = st.file_uploader(
                "Choose Document",
                type=["pdf", "jpg", "jpeg", "png"]
            )

            st.caption(
                "Accepted formats: PDF, JPG, JPEG and PNG. "
                "Maximum file size: 5 MB."
            )

            consent = st.checkbox(
                "I confirm that this document is "
                "authorised for use in this academic project."
            )

            submit_button = st.form_submit_button(
                "Upload Document"
            )

        if submit_button:

            if uploaded_file is None:

                st.warning(
                    "Please select a document."
                )

            elif not consent:

                st.warning(
                    "Please accept the declaration."
                )

            else:

                with st.spinner(
                    "Uploading document securely..."
                ):

                    response = upload_document(
                        client=client,
                        student_id=user["user_id"],
                        application_id=application_id,
                        document_type=document_type,
                        uploaded_file=uploaded_file
                    )

                if response["success"]:

                    st.success(
                        "Document uploaded successfully!"
                    )

                    st.info(
                        "Your document is awaiting verification."
                    )

                else:

                    st.error(response["message"])

    else:

        st.warning(
            "Document uploads are closed "
            "for this application status."
        )

    st.divider()

    # DISPLAY UPLOADED DOCUMENTS

    st.subheader("Uploaded Documents")

    document_result = get_application_documents(
        client,
        application_id
    )

    if not document_result["success"]:

        st.error("Unable to load uploaded documents.")
        return

    documents = document_result["data"]

    # SUMMARY METRICS

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Documents",
        len(documents)
    )

    col2.metric(
        "Pending",
        sum(
            d.get("verification_status") == "Pending"
            for d in documents
        )
    )

    col3.metric(
        "Verified",
        sum(
            d.get("verification_status") == "Verified"
            for d in documents
        )
    )

    if not documents:

        st.info(
            "No documents have been uploaded yet."
        )

        return

    for document in documents:

        with st.container(border=True):

            st.subheader(
                document["document_type"]
            )

            st.write(
                "**File Name:**",
                document["file_name"]
            )

            status = document.get(
                "verification_status",
                "Pending"
            )

            if status == "Pending":

                st.warning("Verification Status: Pending")

            elif status == "Verified":

                st.success("Verification Status: Verified")

            elif status == "Rejected":

                st.error("Verification Status: Rejected")

            else:

                st.info(
                    f"Verification Status: {status}"
                )

            st.write(
                "**Uploaded On:**",
                str(
                    document.get("uploaded_at", "")
                )[:10]
            )

            document_id = document["document_id"]

            if st.button(
                "Prepare Download",
                key=f"prepare_{document_id}"
            ):

                response = download_document(
                    client,
                    document["file_path"]
                )

                if response["success"]:

                    st.download_button(
                        label="Download Document",
                        data=response["data"],
                        file_name=document["file_name"],
                        key=f"download_{document_id}"
                    )

                else:

                    st.error(
                        "Unable to download the document."
                    )

    st.divider()

    st.caption(
        "Documents are stored in private Supabase Storage. "
        "Verification and counsellor review are required."
    )
