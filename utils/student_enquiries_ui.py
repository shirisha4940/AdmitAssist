
import streamlit as st

from utils.enquiries import (
    ENQUIRY_CATEGORIES,
    submit_enquiry,
    get_student_enquiries,
    get_enquiry_summary
)


def show_student_enquiries(client, user):

    # ROLE VALIDATION

    if user["role"] != "student":
        st.error("Access denied.")
        return

    st.title("My Enquiries")

    st.write(
        "Connect with admission counsellors "
        "for personalised guidance and assistance."
    )

    if "enquiry_success" in st.session_state:

        st.success(
            st.session_state.pop("enquiry_success")
        )

    # ENQUIRY SUMMARY

    summary = get_enquiry_summary(
        client,
        user["user_id"]
    )

    if not summary["success"]:
        st.error(summary["message"])
        return

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Enquiries", summary["total"])
    col2.metric("Open", summary["open"])
    col3.metric("In Progress", summary["in_progress"])
    col4.metric("Resolved", summary["resolved"])

    st.divider()

    # STUDENT ENQUIRY FORM

    st.subheader("Submit New Enquiry")

    st.info(
        "If the AI counselling system cannot answer "
        "your question, you can request assistance "
        "from a human admission counsellor."
    )

    with st.form(
        "student_enquiry_form",
        clear_on_submit=True
    ):

        subject = st.text_input(
            "Subject",
            placeholder="Enter your enquiry subject",
            max_chars=200
        )

        category = st.selectbox(
            "Enquiry Category",
            ENQUIRY_CATEGORIES
        )

        message = st.text_area(
            "Your Message",
            placeholder=(
                "Describe your question or concern "
                "in detail..."
            ),
            height=150,
            max_chars=4000
        )

        st.caption(
            "Do not include passwords, identity numbers "
            "or confidential personal documents."
        )

        submitted = st.form_submit_button(
            "Submit Enquiry"
        )

    if submitted:

        if not subject.strip():

            st.warning("Please enter a subject.")

        elif not message.strip():

            st.warning("Please enter your message.")

        else:

            with st.spinner("Submitting your enquiry..."):

                result = submit_enquiry(
                    client,
                    user["user_id"],
                    subject,
                    category,
                    message
                )

            if result["success"]:

                st.session_state.enquiry_success = (
                    result["message"]
                )

                st.rerun()

            else:

                st.error(result["message"])

    # ENQUIRY HISTORY

    st.divider()

    st.subheader("My Enquiry History")

    result = get_student_enquiries(
        client,
        user["user_id"]
    )

    if not result["success"]:
        st.error(result["message"])
        return

    enquiries = result["data"]

    if not enquiries:

        st.info(
            "You have not submitted any enquiries yet."
        )

        return

    # SEARCH AND FILTER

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
            enquiry["category"]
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

    # DISPLAY INDIVIDUAL ENQUIRIES

    for enquiry in filtered_enquiries:

        with st.container(border=True):

            st.subheader(enquiry["subject"])

            status = enquiry["status"]

            if status == "Resolved":

                st.success("Status: Resolved")

            elif status == "In Progress":

                st.warning("Status: In Progress")

            else:

                st.info("Status: Open")

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    "**Category:**",
                    enquiry["category"]
                )

            with col2:

                st.write(
                    "**Submitted On:**",
                    str(enquiry["created_at"])[:10]
                )

            st.caption(
                "Enquiry ID: " +
                enquiry["enquiry_id"]
            )

            st.markdown("**Your Message**")

            st.text(enquiry["message"])

            st.divider()

            # COUNSELLOR RESPONSE

            st.markdown("**Counsellor Response**")

            if enquiry.get("response"):

                st.text(enquiry["response"])

                if enquiry.get("responded_at"):

                    st.caption(
                        "Responded On: " +
                        str(enquiry["responded_at"])[:10]
                    )

            else:

                st.info(
                    "Waiting for a counsellor response."
                )

            # ENQUIRY PROGRESS

            progress_values = {
                "Open": 0.33,
                "In Progress": 0.66,
                "Resolved": 1.0
            }

            st.progress(
                progress_values.get(status, 0.0)
            )

            st.caption(
                "Submitted → Under Review → Resolved"
            )

    st.divider()

    st.caption(
        "AdmitAssist | Human Counsellor Assistance System"
    )

    st.caption(
        "Independent academic project. Counsellor "
        "responses are not official university advice."
    )
