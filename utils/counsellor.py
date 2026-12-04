
# =====================================
# RETRIEVE STUDENT APPLICATIONS
# =====================================

def get_all_applications(client):

    try:

        response = (
            client.table("applications")
            .select("*")
            .order("submitted_at", desc=True)
            .execute()
        )

        return {
            "success": True,
            "data": response.data or []
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e),
            "data": []
        }


# =====================================
# RETRIEVE STUDENT DETAILS
# =====================================

def get_student_details(client, student_id):

    try:

        response = (
            client.table("profiles")
            .select("id, full_name, email, phone")
            .eq("id", student_id)
            .eq("role", "student")
            .single()
            .execute()
        )

        return {
            "success": True,
            "data": response.data
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e),
            "data": None
        }


# =====================================
# RETRIEVE COURSE DETAILS
# =====================================

def get_course_information(client, course_id):

    try:

        response = (
            client.table("courses")
            .select("*")
            .eq("course_id", course_id)
            .single()
            .execute()
        )

        return {
            "success": True,
            "data": response.data
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e),
            "data": None
        }


# =====================================
# APPLICATION DETAILS
# =====================================

def get_application_information(
    client,
    application_id
):

    try:

        response = (
            client.table("applications")
            .select("*")
            .eq("application_id", application_id)
            .single()
            .execute()
        )

        application = response.data

        student_result = get_student_details(
            client,
            application["student_id"]
        )

        course_result = get_course_information(
            client,
            application["course_id"]
        )

        return {
            "success": True,
            "application": application,
            "student": student_result.get("data"),
            "course": course_result.get("data")
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# APPLICATION SUMMARY
# =====================================

def get_counsellor_summary(client):

    result = get_all_applications(client)

    if not result["success"]:

        return result

    applications = result["data"]

    return {
        "success": True,
        "total": len(applications),

        "pending": sum(
            app["status"] == "Pending"
            for app in applications
        ),

        "under_review": sum(
            app["status"] == "Under Review"
            for app in applications
        ),

        "approved": sum(
            app["status"] == "Approved"
            for app in applications
        ),

        "rejected": sum(
            app["status"] == "Rejected"
            for app in applications
        )
    }


# =====================================
# SUBMIT COUNSELLOR DECISION
# =====================================

def submit_application_review(
    client,
    application_id,
    decision,
    feedback
):

    allowed_decisions = [
        "Approved",
        "Rejected",
        "Needs Correction"
    ]

    if decision not in allowed_decisions:

        return {
            "success": False,
            "message": "Invalid review decision."
        }

    if not feedback or not feedback.strip():

        return {
            "success": False,
            "message": "Review feedback is required."
        }

    if len(feedback.strip()) > 2000:

        return {
            "success": False,
            "message": "Feedback is too long."
        }

    try:

        client.rpc(
            "review_application",
            {
                "p_application_id": application_id,
                "p_decision": decision,
                "p_feedback": feedback.strip()
            }
        ).execute()

        return {
            "success": True,
            "message": (
                "Application review submitted "
                "successfully."
            )
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# RETRIEVE REVIEW HISTORY
# =====================================

def get_review_history(
    client,
    application_id
):

    try:

        response = (
            client.table("counsellor_reviews")
            .select("*")
            .eq("application_id", application_id)
            .order("reviewed_at", desc=True)
            .execute()
        )

        return {
            "success": True,
            "data": response.data or []
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e),
            "data": []
        }
