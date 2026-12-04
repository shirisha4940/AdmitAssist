
import streamlit as st

from agents.monitored_workflow import run_monitored_workflow

from utils.applications import get_student_applications
from utils.documents import get_application_documents
from utils.courses import get_all_courses
from utils.escalation_ui import show_escalation_option


# =====================================
# RETRIEVE STUDENT DOCUMENTS
# =====================================

def get_student_documents(client, student_id):

    options = {}

    application_result = get_student_applications(
        client,
        student_id
    )

    if not application_result["success"]:
        return options

    course_result = get_all_courses(client)

    courses = {}

    if course_result["success"]:

        courses = {
            course["course_id"]: course["course"]
            for course in course_result["data"]
        }

    for application in application_result["data"]:

        document_result = get_application_documents(
            client,
            application["application_id"]
        )

        if not document_result["success"]:
            continue

        course_name = courses.get(
            application["course_id"],
            application["course_id"]
        )

        for document in document_result["data"]:

            label = (
                f"{course_name} | "
                f"{document['document_type']} | "
                f"{document['file_name']} | "
                f"{document['document_id']}"
            )

            options[label] = document["document_id"]

    return options


# =====================================
# DISPLAY AGENT DETAILS
# =====================================

def display_agent_details(result):

    execution_path = result.get(
        "execution_path",
        []
    )

    if execution_path:

        with st.expander("View AI Agent Execution"):

            st.write("**Agent Workflow**")

            for index, agent in enumerate(
                execution_path,
                start=1
            ):

                st.write(f"{index}. {agent}")

            st.write(
                "**Selected Route:**",
                result.get("route") or "Unavailable"
            )

            st.write(
                "**Verification Status:**",
                result.get(
                    "verification_status",
                    "Review Required"
                )
            )

    if result.get("requires_human_review"):

        st.warning(
            "Human review or official confirmation "
            "is required for this response."
        )

    elif result.get("success"):

        st.success("Response processing completed.")


# =====================================
# DISPLAY LATEST ESCALATION OPTION
# =====================================

def display_latest_escalation(client, user):

    messages = st.session_state.admission_messages

    for index in range(len(messages) - 1, 0, -1):

        message = messages[index]

        if message["role"] != "assistant":
            continue

        previous_message = messages[index - 1]

        if previous_message["role"] != "user":
            continue

        result = message.get("result") or {}

        show_escalation_option(
            client=client,
            user=user,
            user_query=previous_message["content"],
            ai_response=message["content"],
            execution_path=result.get(
                "execution_path",
                []
            ),
            requires_human_review=(
                result.get("requires_human_review", True)
                or not result.get("success", False)
            )
        )

        break


# =====================================
# CHATBOT INTERFACE
# =====================================

def show_ai_counselling(client, user):

    if user["role"] != "student":

        st.error("Access denied.")
        return

    st.title("AI Admission Counselling")

    st.write(
        "Your intelligent admission assistant "
        "powered by seven cooperating agents."
    )

    st.caption(
        "Gemini AI | LangGraph | Supabase"
    )

    st.info(
        "AdmitAssist is an independent academic "
        "project, not an official university portal. "
        "Do not enter passwords, personal identifiers "
        "or confidential information into the chatbot."
    )

    # =====================================
    # CHAT SESSION MANAGEMENT
    # =====================================

    if (
        st.session_state.get("chat_owner")
        != user["user_id"]
    ):

        st.session_state.chat_owner = user["user_id"]

        st.session_state.admission_messages = []

        st.session_state.submitted_escalations = []

    if "admission_messages" not in st.session_state:

        st.session_state.admission_messages = []

    if "submitted_escalations" not in st.session_state:

        st.session_state.submitted_escalations = []

    # =====================================
    # CHAT CONTROLS
    # =====================================

    col1, col2 = st.columns([3, 1])

    with col1:

        st.subheader("Admission Assistant")

    with col2:

        if st.button(
            "Clear Chat",
            key="clear_admission_chat"
        ):

            st.session_state.admission_messages = []

            st.rerun()

    # =====================================
    # OPTIONAL DOCUMENT SELECTION
    # =====================================

    with st.expander(
        "Select Document for AI Assessment"
    ):

        documents = get_student_documents(
            client,
            user["user_id"]
        )

        selected_document = st.selectbox(
            "Choose an uploaded document",
            ["No document selected"]
            + list(documents.keys()),
            key=f"ai_document_{user['user_id']}"
        )

        document_id = documents.get(
            selected_document
        )

        allow_sample_document_ai = st.checkbox(
            "I confirm that the selected document "
            "contains only fictional test information "
            "and may be processed by Gemini AI.",
            disabled=document_id is None,
            key=(
                f"document_consent_{user['user_id']}_"
                f"{document_id}"
            )
        )

        st.caption(
            "Do not submit real academic certificates "
            "for AI processing during project testing."
        )

    st.divider()

    # =====================================
    # EXAMPLE QUESTIONS
    # =====================================

    st.write("**Suggested Questions**")

    suggestions = [

        "Which course is suitable for programming?",

        "Am I eligible for BCA with 85 percent?",

        "What is my application status?",

        "What documents are required for admission?",

        "Can you verify my uploaded marks card?",

        "What is the admission deadline?"
    ]

    selected_query = None

    columns = st.columns(2)

    for index, question in enumerate(suggestions):

        with columns[index % 2]:

            if st.button(
                question,
                key=f"suggestion_{index}",
                use_container_width=True
            ):

                selected_query = question

    st.divider()

    # =====================================
    # WELCOME MESSAGE
    # =====================================

    if not st.session_state.admission_messages:

        with st.chat_message(
            "assistant",
            avatar=":material/smart_toy:"
        ):

            st.markdown(
                f"Hello, **{user['full_name']}**! "
                "Welcome to AdmitAssist.\n\n"
                "I can help you explore programmes, "
                "understand eligibility, track applications "
                "and assess fictional academic documents.\n\n"
                "You can also request assistance from "
                "a human admission counsellor.\n\n"
                "How can I assist you today?"
            )

    # =====================================
    # DISPLAY CHAT HISTORY
    # =====================================

    for message in st.session_state.admission_messages:

        avatar = (
            ":material/person:"
            if message["role"] == "user"
            else ":material/smart_toy:"
        )

        with st.chat_message(
            message["role"],
            avatar=avatar
        ):

            st.markdown(message["content"])

            if message.get("result"):

                display_agent_details(
                    message["result"]
                )

    # =====================================
    # STUDENT INPUT
    # =====================================

    typed_query = st.chat_input(
        "Ask your admission question...",
        max_chars=1500
    )

    query = typed_query or selected_query

    if query and query.strip():

        query = query.strip()

        st.session_state.admission_messages.append({
            "role": "user",
            "content": query
        })

        with st.chat_message(
            "user",
            avatar=":material/person:"
        ):

            st.markdown(query)

        # =====================================
        # EXECUTE MULTI-AGENT WORKFLOW
        # =====================================

        with st.chat_message(
            "assistant",
            avatar=":material/smart_toy:"
        ):

            with st.spinner(
                "AI agents are processing your request..."
            ):

                try:

                    result = run_monitored_workflow(
                        client=client,
                        student_id=user["user_id"],
                        user_query=query,
                        document_id=document_id,
                        allow_sample_document_ai=(
                            allow_sample_document_ai
                        )
                    )

                except Exception:

                    result = {
                        "success": False,
                        "final_response": (
                            "The AI service is temporarily "
                            "unavailable. Please try again "
                            "or request human counsellor "
                            "assistance."
                        ),
                        "requires_human_review": True,
                        "execution_path": [],
                        "route": "Unavailable",
                        "verification_status": (
                            "Review Required"
                        )
                    }

            final_response = (
                result.get("final_response")
                or "Unable to generate a response."
            )

            st.markdown(final_response)

            display_agent_details(result)

        # =====================================
        # SAVE RESPONSE IN SESSION HISTORY
        # =====================================

        st.session_state.admission_messages.append({
            "role": "assistant",
            "content": final_response,
            "result": result
        })

        # LIMIT SESSION HISTORY

        st.session_state.admission_messages = (
            st.session_state.admission_messages[-40:]
        )

    # =====================================
    # HUMAN COUNSELLOR ESCALATION
    # =====================================

    display_latest_escalation(
        client,
        user
    )
