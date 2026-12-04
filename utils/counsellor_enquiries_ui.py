
import streamlit as st
import pandas as pd

from utils.enquiries import (
    get_all_enquiries,
    get_enquiry_summary,
    respond_to_enquiry
)

from utils.counsellor import get_student_details


def show_counsellor_enquiries(client, user):

    # ROLE VALIDATION

    if user["role"] != "counsellor":
        st.error("Access denied.")
        return

    st.title("Student Enquiries")

    st.write(
        "Review student questions, provide admission "
        "guidance and resolve requests for human assistance."
    )

    if "counsellor_enquiry_success" in st.session_state:

        st.success(
            st.session_state.pop(
                "counsellor_enquiry_success"
            )
        )

    # ENQUIRY SUMMARY

    summary = get_enquiry_summary(client)

    if not summary["success"]:
        st.error(summary["message"])
        return

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Enquiries", summary["total"])
    col2.metric("Open", summary["open"])
    col3.metric("In Progress", summary["in_progress"])
    col4.metric("Resolved", summary["resolved"])

    st.divider()

    # RETRIEVE STUDENT ENQUIRIES

    result = get_all_enquiries(client)

    if not result["success"]:
        st.error(result["message"])
        return

    enquiries = result["data"]

    if not enquiries:
        st.info("No student enquiries available.")
        return

    # SEARCH AND FILTER

    st.subheader("Manage Enquiries")

    col1, col2 = st.columns([2, 1])

    with col1:

        search = st.text_input(
            "Search Enquiries",
            placeholder="Search by subject or category"
        )

    with col2:

        status_filter = st.selectbox(
            "Filter by Status",
            [
                "All",
                "Open",
                "In Progress",
                "Resolved"
            ]
        )

    filtered_enquiries = []

    for enquiry in enquiries:

        searchable_text = (
            enquiry["subject"] + " " +
            enquiry["category"] + " " +
            enquiry["enquiry_id"]
        ).lower()

        matches_search = (
            search.strip().lower() in searchable_text
        )

        matches_status = (
            status_filter == "All"
            or enquiry["status"] == status_filter
        )

        if matches_search and matches_status:

            filtered_enquiries.append(enquiry)

    if not filtered_enquiries:
        st.warning("No matching enquiries found.")
        return

    # ENQUIRIES TABLE

    table_data = []

    for enquiry in filtered_enquiries:

        table_data.append({
            "Subject": enquiry["subject"],
            "Category": enquiry["category"],
            "Status": enquiry["status"],
            "Submitted On": str(
                enquiry["created_at"]
            )[:10]
        })

    st.dataframe(
        pd.DataFrame(table_data),
        use_container_width=True,
        hide_index=True
    )

    # SELECT ENQUIRY

    st.divider()

    st.subheader("Review Student Enquiry")

    enquiry_options = {}

    for enquiry in filtered_enquiries:

        label = (
            f"{enquiry['subject']} | "
            f"{enquiry['status']} | "
            f"{enquiry['enquiry_id']}"
        )

        enquiry_options[label] = enquiry

    selected = st.selectbox(
        "Select Enquiry",
        list(enquiry_options.keys())
    )

    enquiry = enquiry_options[selected]

    enquiry_id = enquiry["enquiry_id"]

    # STUDENT INFORMATION

    student_result = get_student_details(
        client,
        enquiry["student_id"]
    )

    st.subheader("Student Information")

    with st.container(border=True):

        if student_result["success"]:

            student = student_result["data"]

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    "**Student Name:**",
                    student["full_name"]
                )

            with col2:

                st.write(
                    "**Email:**",
                    student["email"]
                )

        else:

            st.warning(
                "Student information could not be loaded."
            )

        st.caption(
            "Student ID: " + enquiry["student_id"]
        )

    # ENQUIRY DETAILS

    st.subheader("Enquiry Details")

    with st.container(border=True):

        st.write(
            "**Subject:**",
            enquiry["subject"]
        )

        st.write(
            "**Category:**",
            enquiry["category"]
        )

        st.write(
            "**Submitted On:**",
            str(enquiry["created_at"])[:10]
        )

        st.caption("Enquiry ID: " + enquiry_id)

        status = enquiry["status"]

        if status == "Resolved":

            st.success("Status: Resolved")

        elif status == "In Progress":

            st.warning("Status: In Progress")

        else:

            st.info("Status: Open")

        st.markdown("**Student Message**")

        st.text(enquiry["message"])

        if enquiry["category"] == "AI Counselling Escalation":

            st.warning(
                "This enquiry requires human assistance "
                "following AI admission counselling."
            )

    # EXISTING RESPONSE

    if enquiry.get("response"):

        st.subheader("Existing Counsellor Response")

        with st.container(border=True):

            st.text(enquiry["response"])

            if enquiry.get("responded_at"):

                st.caption(
                    "Responded On: " +
                    str(enquiry["responded_at"])[:10]
                )

    # PREVENT EDITING RESOLVED ENQUIRIES

    if status == "Resolved":

        st.success(
            "This enquiry has already been resolved."
        )

        return

    # COUNSELLOR RESPONSE FORM

    st.divider()

    st.subheader("Send Counsellor Response")

    with st.form(
        f"counsellor_response_{enquiry_id}"
    ):

        response = st.text_area(
            "Your Response",
            value=enquiry.get("response") or "",
            placeholder=(
                "Provide clear admission guidance "
                "to the student..."
            ),
            height=180,
            max_chars=4000
        )

        new_status = st.radio(
            "Update Enquiry Status",
            [
                "In Progress",
                "Resolved"
            ],
            horizontal=True
        )

        st.caption(
            "In Progress: Further assistance is required."
        )

        st.caption(
            "Resolved: The student's enquiry has been answered."
        )

        confirmed = st.checkbox(
            "I have reviewed the student's enquiry "
            "and confirmed my response."
        )

        submitted = st.form_submit_button(
            "Submit Response"
        )

    if submitted:

        if not response.strip():

            st.warning("Please enter a response.")

        elif not confirmed:

            st.warning(
                "Please confirm your response."
            )

        else:

            with st.spinner(
                "Saving counsellor response..."
            ):

                response_result = respond_to_enquiry(
                    client,
                    enquiry_id,
                    response,
                    new_status
                )

            if response_result["success"]:

                st.session_state[
                    "counsellor_enquiry_success"
                ] = response_result["message"]

                st.rerun()

            else:

                st.error(response_result["message"])

    st.divider()

    st.caption(
        "AdmitAssist | Human Counsellor Assistance System"
    )

    st.caption(
        "Independent academic project. Confirm official "
        "admission requirements with the university."
    )
