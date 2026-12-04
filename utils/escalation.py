
from utils.enquiries import submit_enquiry


def escalate_to_counsellor(
    client,
    student_id,
    user_query,
    ai_response,
    execution_path=None
):

    if not user_query or not user_query.strip():

        return {
            "success": False,
            "message": "A student question is required."
        }

    if isinstance(execution_path, (list, tuple)):

        path = " -> ".join(
            str(agent) for agent in execution_path
        )

    else:

        path = str(execution_path or "Not available")

    subject = (
        "AI Counselling Escalation: "
        + user_query.strip()
    )[:200]

    message = (
        "HUMAN COUNSELLOR ASSISTANCE REQUEST\n\n"

        "Student Question:\n"
        + user_query.strip()[:1000]

        + "\n\nAI Counselling Response:\n"
        + str(ai_response or "Not available")[:2000]

        + "\n\nAgent Execution Path:\n"
        + path[:500]

        + "\n\nReason for Escalation:\n"
        "The student has requested human assistance "
        "following AI admission counselling.\n\n"

        "Please review the question and provide "
        "appropriate admission guidance."
    )

    return submit_enquiry(
        client=client,
        student_id=student_id,
        subject=subject,
        category="AI Counselling Escalation",
        message=message[:4000]
    )
