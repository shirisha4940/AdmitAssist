
# =====================================
# DATABASE RECORD COUNT
# =====================================

def count_records(client, table_name, filters=None):

    query = client.table(table_name).select(
        "*",
        count="exact",
        head=True
    )

    filters = dict(filters or {})

    if table_name == "documents":

        filters.setdefault(
            "is_superseded",
            False
        )

    for column, value in filters.items():

        query = query.eq(column, value)

    response = query.execute()

    return response.count or 0


# =====================================
# ADMIN DASHBOARD STATISTICS
# =====================================

def get_admin_summary(client):

    try:

        # USER STATISTICS

        total_users = count_records(
            client, "profiles"
        )

        total_students = count_records(
            client, "profiles",
            {"role": "student"}
        )

        total_counsellors = count_records(
            client, "profiles",
            {"role": "counsellor"}
        )

        total_admins = count_records(
            client, "profiles",
            {"role": "admin"}
        )

        # COURSE STATISTICS

        total_courses = count_records(
            client, "courses"
        )

        verified_courses = count_records(
            client, "courses",
            {"eligibility_verified": True}
        )

        # APPLICATION STATISTICS

        total_applications = count_records(
            client, "applications"
        )

        pending_applications = count_records(
            client, "applications",
            {"status": "Pending"}
        )

        under_review_applications = count_records(
            client, "applications",
            {"status": "Under Review"}
        )

        approved_applications = count_records(
            client, "applications",
            {"status": "Approved"}
        )

        rejected_applications = count_records(
            client, "applications",
            {"status": "Rejected"}
        )

        # DOCUMENT STATISTICS

        total_documents = count_records(
            client, "documents"
        )

        verified_documents = count_records(
            client, "documents",
            {"verification_status": "Verified"}
        )

        pending_documents = count_records(
            client, "documents",
            {"verification_status": "Pending"}
        )

        rejected_documents = count_records(
            client, "documents",
            {"verification_status": "Rejected"}
        )

        correction_documents = count_records(
            client, "documents",
            {"verification_status": "Needs Correction"}
        )

        # ENQUIRY STATISTICS

        total_enquiries = count_records(
            client, "student_enquiries"
        )

        open_enquiries = count_records(
            client, "student_enquiries",
            {"status": "Open"}
        )

        in_progress_enquiries = count_records(
            client, "student_enquiries",
            {"status": "In Progress"}
        )

        resolved_enquiries = count_records(
            client, "student_enquiries",
            {"status": "Resolved"}
        )

        ai_escalations = count_records(
            client, "student_enquiries",
            {"category": "AI Counselling Escalation"}
        )

        # AI AND FAQ STATISTICS

        total_agent_logs = count_records(
            client, "agent_logs"
        )

        total_faqs = count_records(
            client, "admission_faq"
        )

        total_reviews = count_records(
            client, "counsellor_reviews"
        )

        return {

            "success": True,

            "total_users": total_users,
            "total_students": total_students,
            "total_counsellors": total_counsellors,
            "total_admins": total_admins,

            "total_courses": total_courses,
            "verified_courses": verified_courses,

            "total_applications": total_applications,
            "pending_applications": pending_applications,
            "under_review_applications": (
                under_review_applications
            ),
            "approved_applications": approved_applications,
            "rejected_applications": rejected_applications,

            "total_documents": total_documents,
            "verified_documents": verified_documents,
            "pending_documents": pending_documents,
            "rejected_documents": rejected_documents,
            "correction_documents": correction_documents,

            "total_enquiries": total_enquiries,
            "open_enquiries": open_enquiries,
            "in_progress_enquiries": in_progress_enquiries,
            "resolved_enquiries": resolved_enquiries,
            "ai_escalations": ai_escalations,

            "total_agent_logs": total_agent_logs,
            "total_faqs": total_faqs,
            "total_reviews": total_reviews,

            "total_agents": 7
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# RETRIEVE RECENT APPLICATIONS
# =====================================

def get_recent_applications(client, limit=5):

    try:

        response = (
            client.table("applications")
            .select("*")
            .order("submitted_at", desc=True)
            .limit(limit)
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
# RETRIEVE RECENT ENQUIRIES
# =====================================

def get_recent_enquiries(client, limit=5):

    try:

        response = (
            client.table("student_enquiries")
            .select("*")
            .order("created_at", desc=True)
            .limit(limit)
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
# RETRIEVE ALL USER PROFILES
# =====================================

def get_all_users(client):

    try:

        response = (
            client.table("profiles")
            .select("*")
            .order("created_at", desc=True)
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
# RETRIEVE AI AGENT LOGS
# =====================================

def get_agent_logs(client, limit=100):

    try:

        response = (
            client.table("agent_logs")
            .select("*")
            .order("created_at", desc=True)
            .limit(limit)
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
