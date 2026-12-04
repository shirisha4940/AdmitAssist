
import streamlit as st
from urllib.parse import urlparse

from agents.admission_faq import (
    get_all_faqs,
    admission_faq_agent
)

from agents.verification import verification_agent


def show_admission_faq(client):

    st.title("Admission FAQ")

    st.write(
        "Find answers to frequently asked "
        "admission questions."
    )

    st.caption(
        "Admission Information | Student Assistance"
    )

    # RETRIEVE FAQ RECORDS

    result = get_all_faqs(client)

    if not result["success"]:

        st.error(result["message"])

        return

    faqs = result["data"]

    if not faqs:

        st.info("No FAQ records are available.")

        return

    # SUMMARY METRICS

    categories = sorted({
        faq["category"]
        for faq in faqs
        if faq.get("category")
    })

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Questions",
        len(faqs)
    )

    col2.metric(
        "Categories",
        len(categories)
    )

    col3.metric(
        "AI Assistance",
        "Available"
    )

    st.divider()

    # SEARCH AND FILTER

    st.subheader("Explore Frequently Asked Questions")

    col1, col2 = st.columns([2, 1])

    with col1:

        search = st.text_input(
            "Search Questions",
            placeholder="Search fees, documents, eligibility..."
        )

    with col2:

        selected_category = st.selectbox(
            "Select Category",
            ["All Categories"] + categories
        )

    filtered_faqs = []

    for faq in faqs:

        question = faq.get("question", "")

        answer = faq.get("answer", "")

        category = faq.get("category", "")

        matches_search = (
            search.lower().strip()
            in (question + " " + answer).lower()
        )

        matches_category = (
            selected_category == "All Categories"
            or category == selected_category
        )

        if matches_search and matches_category:

            filtered_faqs.append(faq)

    st.caption(
        f"Showing {len(filtered_faqs)} "
        f"of {len(faqs)} questions"
    )

    # DISPLAY FAQ RECORDS

    if not filtered_faqs:

        st.warning(
            "No matching questions found."
        )

    for faq in filtered_faqs:

        with st.expander(faq["question"]):

            st.caption(
                f"Category: {faq.get('category', 'General')}"
            )

            st.write(faq["answer"])

            source_url = faq.get("source_url")

            if source_url:

                parsed = urlparse(source_url)

                if (
                    parsed.scheme == "https"
                    and parsed.hostname in [
                        "chanakyauniversity.edu.in",
                        "www.chanakyauniversity.edu.in"
                    ]
                ):

                    st.link_button(
                        "View Official Source",
                        source_url
                    )

    st.divider()

    # AI FAQ ASSISTANCE

    st.subheader("Still Have a Question?")

    st.write(
        "Ask our AI Admission FAQ Agent "
        "for additional assistance."
    )

    st.info(
        "Do not enter passwords, confidential "
        "information or personal identifiers."
    )

    with st.form("ai_faq_form"):

        user_query = st.text_area(
            "Enter Your Question",
            placeholder=(
                "Example: What documents "
                "are required for admission?"
            ),
            max_chars=1500
        )

        submitted = st.form_submit_button(
            "Ask AI Assistant"
        )

    if submitted:

        if not user_query.strip():

            st.warning(
                "Please enter your question."
            )

        else:

            with st.spinner(
                "AI agents are reviewing your question..."
            ):

                ai_result = admission_faq_agent(
                    client,
                    user_query
                )

                verified_result = verification_agent(
                    user_query,
                    ai_result,
                    faqs
                )

            st.subheader("AI Admission Response")

            st.markdown(
                verified_result["response"]
            )

            with st.expander("AI Agent Execution"):

                st.write(
                    "1. Admission FAQ Agent"
                )

                st.write(
                    "2. Verification Agent"
                )

                st.write(
                    "Verification Status:",
                    verified_result["status"]
                )

            if verified_result.get(
                "requires_human_review"
            ):

                st.warning(
                    "Human review or official "
                    "confirmation is required."
                )

    st.divider()

    st.caption(
        "AdmitAssist is an independent academic "
        "project and not an official university "
        "admission portal."
    )
