
import streamlit as st
import hashlib

from utils.escalation import escalate_to_counsellor


def show_escalation_option(
    client,
    user,
    user_query,
    ai_response,
    execution_path=None,
    requires_human_review=True
):

    if user["role"] != "student":
        return

    if not user_query or not ai_response:
        return

    # UNIQUE REQUEST IDENTIFIER

    request_text = (
        str(user["user_id"])
        + str(user_query)
        + str(ai_response)
    )

    request_id = hashlib.sha256(
        request_text.encode("utf-8")
    ).hexdigest()

    if "submitted_escalations" not in st.session_state:

        st.session_state.submitted_escalations = []

    st.divider()

    st.subheader("Human Counsellor Assistance")

    if requires_human_review:

        st.warning(
            "Human counsellor review is recommended "
            "for this question."
        )

    else:

        st.info(
            "You can request additional assistance "
            "from a human counsellor if required."
        )

    # PREVENT REPEATED SUBMISSIONS

    if request_id in st.session_state.submitted_escalations:

        st.success(
            "This question has already been forwarded "
            "to a counsellor."
        )

        st.caption(
            "Open My Enquiries to track the response."
        )

        return

    with st.expander(
        "Request Human Assistance",
        expanded=False
    ):

        st.write(
            "Your question and the AI response will "
            "be shared with an admission counsellor."
        )

        st.markdown("**Question to be shared:**")

        st.text(user_query[:1000])

        st.markdown("**AI response to be shared:**")

        st.text(ai_response[:2000])

        st.caption(
            "Do not submit confidential information, "
            "passwords or personal identity numbers."
        )

        consent = st.checkbox(
            "I agree to share this question and "
            "AI response with a counsellor.",
            key=f"escalation_consent_{request_id}"
        )

        submitted = st.button(
            "Send Request to Counsellor",
            key=f"escalation_button_{request_id}",
            disabled=not consent
        )

        if submitted and consent:

            with st.spinner(
                "Forwarding your request..."
            ):

                result = escalate_to_counsellor(
                    client=client,
                    student_id=user["user_id"],
                    user_query=user_query,
                    ai_response=ai_response,
                    execution_path=execution_path
                )

            if result["success"]:

                st.session_state.submitted_escalations.append(
                    request_id
                )

                st.rerun()

            else:

                st.error(result["message"])
