
import math


# =====================================
# SUBMIT ADMISSION APPLICATION
# =====================================

def submit_application(
    client,
    student_id,
    course_id,
    qualification,
    percentage,
    category
):

    try:

        percentage = float(percentage)

        if not math.isfinite(percentage):
            raise ValueError("Invalid percentage.")

        if percentage < 0 or percentage > 100:
            raise ValueError(
                "Percentage must be between 0 and 100."
            )

        if not qualification.strip():
            raise ValueError(
                "Qualification is required."
            )

        if not course_id or not student_id:
            raise ValueError(
                "Student and course details are required."
            )

        application_data = {
            "student_id": student_id,
            "course_id": course_id,
            "qualification": qualification.strip(),
            "percentage": round(percentage, 2),
            "category": category
        }

        response = (
            client.table("applications")
            .insert(application_data)
            .execute()
        )

        if response.data:

            return {
                "success": True,
                "message": "Application submitted successfully!",
                "data": response.data[0]
            }

        return {
            "success": False,
            "message": "Application submission could not be confirmed.",
            "data": None
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e),
            "data": None
        }


# =====================================
# GET STUDENT APPLICATIONS
# =====================================

def get_student_applications(client, student_id):

    try:

        response = (
            client.table("applications")
            .select("*")
            .eq("student_id", student_id)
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
# GET APPLICATION DETAILS
# =====================================

def get_application_details(
    client,
    application_id,
    student_id
):

    try:

        response = (
            client.table("applications")
            .select("*")
            .eq("application_id", application_id)
            .eq("student_id", student_id)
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
# APPLICATION STATUS SUMMARY
# =====================================

def get_application_summary(client, student_id):

    result = get_student_applications(
        client,
        student_id
    )

    if not result["success"]:
        return result

    applications = result["data"]

    summary = {
        "total": len(applications),
        "pending": 0,
        "under_review": 0,
        "approved": 0,
        "rejected": 0
    }

    for application in applications:

        status = application.get("status")

        if status == "Pending":
            summary["pending"] += 1

        elif status == "Under Review":
            summary["under_review"] += 1

        elif status == "Approved":
            summary["approved"] += 1

        elif status == "Rejected":
            summary["rejected"] += 1

    return {
        "success": True,
        "data": summary
    }
