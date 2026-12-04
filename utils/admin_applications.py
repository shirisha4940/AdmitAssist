
from utils.counsellor import (
    get_application_information,
    get_review_history
)

from utils.documents import get_application_documents

from utils.counsellor_documents import (
    get_verification_history
)


# =====================================
# RETRIEVE ALL APPLICATIONS
# =====================================

def get_admin_applications(client):

    try:

        applications = []
        page_size = 500
        offset = 0

        while True:

            response = (
                client.table("applications")
                .select("*")
                .order("submitted_at", desc=True)
                .order("application_id")
                .range(offset, offset + page_size - 1)
                .execute()
            )

            records = response.data or []

            applications.extend(records)

            if len(records) < page_size:

                break

            offset += page_size

        return {
            "success": True,
            "data": applications
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e),
            "data": []
        }


# =====================================
# APPLICATION STATISTICS
# =====================================

def get_application_statistics(applications):

    return {

        "total": len(applications),

        "pending": sum(
            1 for app in applications
            if app["status"] == "Pending"
        ),

        "under_review": sum(
            1 for app in applications
            if app["status"] == "Under Review"
        ),

        "approved": sum(
            1 for app in applications
            if app["status"] == "Approved"
        ),

        "rejected": sum(
            1 for app in applications
            if app["status"] == "Rejected"
        )
    }


# =====================================
# SEARCH AND FILTER APPLICATIONS
# =====================================

def filter_applications(
    applications,
    students,
    courses,
    search="",
    status_filter="All Statuses",
    course_filter="All Courses"
):

    filtered = []

    search = search.strip().lower()

    for application in applications:

        student = students.get(
            application["student_id"],
            {}
        )

        course_name = courses.get(
            application["course_id"],
            application["course_id"]
        )

        searchable_text = (
            str(application["application_id"])
            + " "
            + str(student.get("full_name") or "")
            + " "
            + str(student.get("email") or "")
            + " "
            + str(course_name)
        ).lower()

        if search not in searchable_text:

            continue

        if status_filter != "All Statuses":

            if application["status"] != status_filter:

                continue

        if course_filter != "All Courses":

            if application["course_id"] != course_filter:

                continue

        filtered.append(application)

    return filtered


# =====================================
# COMPLETE APPLICATION DETAILS
# =====================================

def get_admin_application_details(
    client,
    application_id
):

    try:

        result = get_application_information(
            client,
            application_id
        )

        if not result["success"]:

            return result

        document_result = get_application_documents(
            client,
            application_id
        )

        if not document_result["success"]:

            return {
                "success": False,
                "message": document_result["message"]
            }

        review_result = get_review_history(
            client,
            application_id
        )

        if not review_result["success"]:

            return {
                "success": False,
                "message": review_result["message"]
            }

        documents = document_result["data"]

        verification_records = {}

        for document in documents:

            history = get_verification_history(
                client,
                document["document_id"]
            )

            verification_records[
                document["document_id"]
            ] = history

        return {

            "success": True,

            "application": result["application"],

            "student": result["student"],

            "course": result["course"],

            "documents": documents,

            "review_history": review_result["data"],

            "verification_records": verification_records
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# DOCUMENT VERIFICATION STATISTICS
# =====================================

def get_document_statistics(documents):

    active_documents = [

        doc for doc in documents

        if not doc.get("is_superseded", False)
    ]

    replaced_documents = [

        doc for doc in documents

        if doc.get("is_superseded", False)
    ]

    return {

        "total": len(active_documents),

        "verified": sum(
            doc["verification_status"] == "Verified"
            for doc in active_documents
        ),

        "pending": sum(
            doc["verification_status"] == "Pending"
            for doc in active_documents
        ),

        "rejected": sum(
            doc["verification_status"] == "Rejected"
            for doc in active_documents
        ),

        "needs_correction": sum(
            doc["verification_status"] == "Needs Correction"
            for doc in active_documents
        ),

        "superseded": len(replaced_documents)
    }
