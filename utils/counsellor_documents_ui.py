
import streamlit as st
import pandas as pd
import mimetypes

from utils.counsellor_documents import (
    get_all_documents,
    get_document_summary,
    get_document_information,
    download_review_document,
    submit_document_review,
    get_verification_history
)


def show_document_verification(client, user):

    # ROLE VALIDATION

    if user["role"] != "counsellor":
        st.error("Access denied.")
        return

    st.title("Document Verification")

    st.write(
        "Review student admission documents "
        "and record human verification decisions."
    )

    if "document_review_success" in st.session_state:

        st.success(
            st.session_state.pop(
                "document_review_success"
            )
        )

    # DOCUMENT SUMMARY

    summary = get_document_summary(client)

    if not summary["success"]:
        st.error(summary["message"])
        return

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Documents", summary["total"])
    col2.metric("Pending", summary["pending"])
    col3.metric("Verified", summary["verified"])
    col4.metric("Rejected", summary["rejected"])
    col5.metric(
        "Needs Correction",
        summary["needs_correction"]
    )

    st.divider()

    # RETRIEVE DOCUMENTS

    result = get_all_documents(client)

    if not result["success"]:
        st.error(result["message"])
        return

    documents = result["data"]

    if not documents:
        st.info("No documents have been uploaded.")
        return

    # SEARCH AND FILTER

    st.subheader("Uploaded Documents")

    col1, col2 = st.columns([2, 1])

    with col1:

        search = st.text_input(
            "Search Documents",
            placeholder="Search by file name or document type"
        )

    with col2:

        status_filter = st.selectbox(
            "Verification Status",
            [
                "All",
                "Pending",
                "Verified",
                "Rejected",
                "Needs Correction"
            ]
        )

    filtered_documents = []

    for document in documents:

        searchable_text = (
            document["file_name"] + " " +
            document["document_type"]
        ).lower()

        matches_search = (
            search.strip().lower() in searchable_text
        )

        matches_status = (
            status_filter == "All"
            or document["verification_status"]
            == status_filter
        )

        if matches_search and matches_status:
            filtered_documents.append(document)

    if not filtered_documents:
        st.warning("No matching documents found.")
        return

    # DOCUMENT TABLE

    table_data = []

    for document in filtered_documents:

        table_data.append({

            "Document Type":
                document["document_type"],

            "File Name":
                document["file_name"],

            "Status":
                document["verification_status"],

            "Uploaded On":
                str(document["uploaded_at"])[:10]
        })

    st.dataframe(
        pd.DataFrame(table_data),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # SELECT DOCUMENT

    st.subheader("Select Document for Verification")

    document_options = {}

    for document in filtered_documents:

        label = (
            f"{document['document_type']} | "
            f"{document['file_name']} | "
            f"{document['verification_status']} | "
            f"{document['document_id']}"
        )

        document_options[label] = (
            document["document_id"]
        )

    selected_document = st.selectbox(
        "Choose Document",
        list(document_options.keys())
    )

    document_id = document_options[selected_document]

    # RETRIEVE COMPLETE INFORMATION

    details = get_document_information(
        client,
        document_id
    )

    if not details["success"]:
        st.error(details["message"])
        return

    document = details["document"]
    application = details["application"]
    student = details.get("student") or {}
    course = details.get("course") or {}

    # STUDENT INFORMATION

    st.subheader("Student Information")

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:

            st.write(
                "**Student Name:**",
                student.get("full_name", "Unavailable")
            )

            st.write(
                "**Email:**",
                student.get("email", "Unavailable")
            )

            st.write(
                "**Programme:**",
                course.get("course", "Unavailable")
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
                "**Application Status:**",
                application["status"]
            )

    # DOCUMENT INFORMATION

    st.subheader("Document Information")

    with st.container(border=True):

        st.write(
            "**Document Type:**",
            document["document_type"]
        )

        st.write(
            "**File Name:**",
            document["file_name"]
        )

        st.write(
            "**Verification Status:**",
            document["verification_status"]
        )

        st.write(
            "**Application ID:**",
            document["application_id"]
        )

        st.write(
            "**Document ID:**",
            document_id
        )

        st.caption(
            "Documents are stored in private "
            "Supabase Storage."
        )

    # SECURE DOCUMENT DOWNLOAD

    st.subheader("View or Download Document")

    if st.button(
        "Load Document",
        key=f"load_{document_id}"
    ):

        with st.spinner("Retrieving document securely..."):

            download_result = download_review_document(
                client,
                document_id
            )

        if not download_result["success"]:

            st.error(download_result["message"])

        else:

            file_data = download_result["data"]
            file_name = download_result["file_name"]

            mime_type = (
                mimetypes.guess_type(file_name)[0]
                or "application/octet-stream"
            )

            st.success("Document retrieved successfully.")

            if file_name.lower().endswith(
                (".jpg", ".jpeg", ".png")
            ):

                st.image(
                    file_data,
                    caption=file_name,
                    use_container_width=True
                )

            elif file_name.lower().endswith(".pdf"):

                st.info(
                    "Download the PDF and open it "
                    "to review its contents."
                )

            st.download_button(
                label="Download Document",
                data=file_data,
                file_name=file_name,
                mime=mime_type,
                key=f"download_{document_id}"
            )

    # HUMAN VERIFICATION

    st.divider()

    st.subheader("Human Verification Decision")

    st.warning(
        "Review the document carefully before "
        "submitting a verification decision. "
        "This is an academic project assessment, "
        "not official document authentication."
    )

    if application["status"] in [
        "Approved",
        "Rejected"
    ]:

        st.info(
            "This application has already been finalised. "
            "Document decisions cannot be changed."
        )

    else:

        with st.form(
            f"verification_form_{document_id}"
        ):

            decision = st.radio(
                "Verification Decision",
                [
                    "Needs Correction",
                    "Verified",
                    "Rejected"
                ]
            )

            remarks = st.text_area(
                "Verification Remarks",
                placeholder=(
                    "Enter your observations and "
                    "verification feedback."
                ),
                max_chars=2000
            )

            confirmed = st.checkbox(
                "I confirm that I have manually "
                "reviewed the uploaded document."
            )

            submitted = st.form_submit_button(
                "Submit Verification"
            )

        if submitted:

            if not remarks.strip():

                st.warning(
                    "Please enter verification remarks."
                )

            elif not confirmed:

                st.warning(
                    "Please confirm that you have "
                    "reviewed the document."
                )

            else:

                with st.spinner(
                    "Saving verification decision..."
                ):

                    review_result = submit_document_review(
                        client,
                        document_id,
                        decision,
                        remarks
                    )

                if review_result["success"]:

                    st.session_state[
                        "document_review_success"
                    ] = review_result["message"]

                    st.rerun()

                else:

                    st.error(review_result["message"])

    # VERIFICATION HISTORY

    st.divider()

    st.subheader("Verification History")

    history_result = get_verification_history(
        client,
        document_id
    )

    if not history_result["success"]:

        st.error(history_result["message"])

    elif not history_result["data"]:

        st.info("No verification history available.")

    else:

        for review in history_result["data"]:

            with st.container(border=True):

                st.write(
                    "**Verification Result:**",
                    review["result"]
                )

                st.write(
                    "**Verification Method:**",
                    review.get(
                        "verification_method",
                        "Not recorded"
                    )
                )

                st.write(
                    "**Remarks:**",
                    review.get("remarks") or "No remarks"
                )

                if review.get("confidence") is not None:

                    st.write(
                        "**AI Confidence:**",
                        f"{review['confidence']}%"
                    )

                st.caption(
                    "Verified On: " +
                    str(review["verified_at"])[:10]
                )

    st.caption(
        "AdmitAssist | Human-in-the-Loop "
        "Document Verification System"
    )
