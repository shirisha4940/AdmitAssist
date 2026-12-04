
from typing import TypedDict, Any, Optional

from langgraph.graph import StateGraph, START, END

from agents.supervisor import supervisor_agent

from agents.course_counselling import (
    course_counselling_agent
)

from agents.eligibility_checker import (
    eligibility_query_agent
)

from agents.document_verification import (
    verify_uploaded_document
)

from agents.application_tracking import (
    application_tracking_agent
)

from agents.admission_faq import (
    admission_faq_agent,
    get_all_faqs
)

from agents.verification import verification_agent

from utils.courses import get_all_courses


# =====================================
# SHARED WORKFLOW STATE
# =====================================

class AdmissionState(TypedDict, total=False):

    user_query: str

    client: Any

    student_id: str

    document_id: Optional[str]

    allow_sample_document_ai: bool

    route: str

    supervisor_result: dict

    agent_result: dict

    source_context: Any

    verification_result: dict

    final_response: str

    requires_human_review: bool

    execution_path: list[str]


# =====================================
# SUPERVISOR NODE
# =====================================

def supervisor_node(state):

    result = supervisor_agent(
        state["user_query"]
    )

    return {
        "supervisor_result": result,
        "route": result.get(
            "route",
            "human_review"
        ),
        "execution_path": ["Supervisor Agent"]
    }


# =====================================
# CONDITIONAL ROUTING
# =====================================

def select_route(state):

    available_routes = [
        "course_counselling",
        "eligibility_checker",
        "document_verification",
        "application_tracking",
        "admission_faq",
        "human_review"
    ]

    route = state.get(
        "route",
        "human_review"
    )

    if route not in available_routes:

        return "human_review"

    return route


# =====================================
# COURSE COUNSELLING NODE
# =====================================

def course_counselling_node(state):

    result = course_counselling_agent(
        state["client"],
        state["user_query"]
    )

    courses = get_all_courses(
        state["client"]
    )

    return {
        "agent_result": result,

        "source_context": courses.get(
            "data",
            []
        ),

        "execution_path": (
            state["execution_path"]
            + ["Course Counselling Agent"]
        )
    }


# =====================================
# ELIGIBILITY CHECKER NODE
# =====================================

def eligibility_checker_node(state):

    result = eligibility_query_agent(
        state["client"],
        state["user_query"]
    )

    courses = get_all_courses(
        state["client"]
    )

    return {
        "agent_result": result,

        "source_context": courses.get(
            "data",
            []
        ),

        "execution_path": (
            state["execution_path"]
            + ["Eligibility Checker Agent"]
        )
    }


# =====================================
# DOCUMENT VERIFICATION NODE
# =====================================

def document_verification_node(state):

    document_id = state.get("document_id")

    if not document_id:

        result = {
            "success": True,

            "agent_name": "Document Verification Agent",

            "response": (
                "Please select an uploaded document "
                "before requesting AI assessment."
            ),

            "requires_human_review": True
        }

    elif not state.get(
        "allow_sample_document_ai",
        False
    ):

        result = {
            "success": True,

            "agent_name": "Document Verification Agent",

            "response": (
                "AI document assessment is restricted "
                "to authorised fictional test documents. "
                "Other documents require manual review."
            ),

            "requires_human_review": True
        }

    else:

        result = verify_uploaded_document(
            state["client"],
            state["student_id"],
            document_id
        )

    return {
        "agent_result": result,

        "source_context": {
            "authenticity_confirmed": False,
            "human_review_required": True
        },

        "execution_path": (
            state["execution_path"]
            + ["Document Verification Agent"]
        )
    }


# =====================================
# APPLICATION TRACKING NODE
# =====================================

def application_tracking_node(state):

    result = application_tracking_agent(
        state["client"],
        state["student_id"]
    )

    return {
        "agent_result": result,

        "source_context": None,

        "execution_path": (
            state["execution_path"]
            + ["Application Tracking Agent"]
        )
    }


# =====================================
# ADMISSION FAQ NODE
# =====================================

def admission_faq_node(state):

    result = admission_faq_agent(
        state["client"],
        state["user_query"]
    )

    faqs = get_all_faqs(
        state["client"]
    )

    return {
        "agent_result": result,

        "source_context": faqs.get(
            "data",
            []
        ),

        "execution_path": (
            state["execution_path"]
            + ["Admission FAQ Agent"]
        )
    }


# =====================================
# HUMAN REVIEW NODE
# =====================================

def human_review_node(state):

    message = (
        "Your request requires assistance "
        "from a human counsellor. Automatic "
        "assessment cannot be completed."
    )

    return {
        "final_response": message,

        "requires_human_review": True,

        "execution_path": (
            state["execution_path"]
            + ["Human Review Required"]
        )
    }


# =====================================
# VERIFICATION NODE
# =====================================

def verification_node(state):

    result = verification_agent(
        state["user_query"],
        state["agent_result"],
        state.get("source_context")
    )

    supervisor_review = (
        state.get("supervisor_result", {})
        .get("requires_human_review", True)
    )

    return {
        "verification_result": result,

        "final_response": result["response"],

        "requires_human_review": (
            supervisor_review
            or result.get(
                "requires_human_review",
                True
            )
        ),

        "execution_path": (
            state["execution_path"]
            + ["Verification Agent"]
        )
    }


# =====================================
# BUILD LANGGRAPH WORKFLOW
# =====================================

def build_workflow():

    workflow = StateGraph(AdmissionState)

    workflow.add_node(
        "supervisor",
        supervisor_node
    )

    workflow.add_node(
        "course_counselling",
        course_counselling_node
    )

    workflow.add_node(
        "eligibility_checker",
        eligibility_checker_node
    )

    workflow.add_node(
        "document_verification",
        document_verification_node
    )

    workflow.add_node(
        "application_tracking",
        application_tracking_node
    )

    workflow.add_node(
        "admission_faq",
        admission_faq_node
    )

    workflow.add_node(
        "human_review",
        human_review_node
    )

    workflow.add_node(
        "verification",
        verification_node
    )

    workflow.add_edge(
        START,
        "supervisor"
    )

    workflow.add_conditional_edges(
        "supervisor",
        select_route,
        {
            "course_counselling": "course_counselling",

            "eligibility_checker": "eligibility_checker",

            "document_verification": "document_verification",

            "application_tracking": "application_tracking",

            "admission_faq": "admission_faq",

            "human_review": "human_review"
        }
    )

    specialist_nodes = [
        "course_counselling",
        "eligibility_checker",
        "document_verification",
        "application_tracking",
        "admission_faq"
    ]

    for node in specialist_nodes:

        workflow.add_edge(
            node,
            "verification"
        )

    workflow.add_edge(
        "verification",
        END
    )

    workflow.add_edge(
        "human_review",
        END
    )

    return workflow.compile()


# =====================================
# EXECUTE COMPLETE WORKFLOW
# =====================================

def run_admission_workflow(
    client,
    student_id,
    user_query,
    document_id=None,
    allow_sample_document_ai=False
):

    if not user_query or not user_query.strip():

        return {
            "success": False,
            "final_response": "Please enter a question.",
            "requires_human_review": True,
            "execution_path": []
        }

    try:

        workflow = build_workflow()

        initial_state = {
            "client": client,

            "student_id": student_id,

            "user_query": user_query,

            "document_id": document_id,

            "allow_sample_document_ai": (
                allow_sample_document_ai
            ),

            "execution_path": []
        }

        result = workflow.invoke(
            initial_state
        )

        verification = result.get(
            "verification_result",
            {}
        )

        return {
            "success": verification.get(
                "success",
                False
            ),

            "route": result.get("route"),

            "final_response": result.get(
                "final_response",
                "No response generated."
            ),

            "requires_human_review": result.get(
                "requires_human_review",
                True
            ),

            "execution_path": result.get(
                "execution_path",
                []
            ),

            "verification_status": verification.get(
                "status",
                "Review Required"
            )
        }

    except Exception:

        return {
            "success": False,

            "final_response": (
                "The admission workflow could not "
                "complete your request. Please try again."
            ),

            "requires_human_review": True,

            "execution_path": []
        }
