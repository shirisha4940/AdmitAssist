
from utils.documents import download_document


# =====================================
# GET ALL ACTIVE DOCUMENTS
# =====================================

def get_all_documents(client):

    try:

        response = (

            client.table("documents")

            .select("*")

            .eq("is_superseded", False)

            .order("uploaded_at", desc=True)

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
# GET DOCUMENT SUMMARY
# =====================================

def get_document_summary(client):

    result = get_all_documents(client)

    if not result["success"]:

        return result

    documents = result["data"]

    return {

        "success": True,

        "total": len(documents),

        "pending": sum(
            doc["verification_status"] == "Pending"
            for doc in documents
        ),

        "verified": sum(
            doc["verification_status"] == "Verified"
            for doc in documents
        ),

        "rejected": sum(
            doc["verification_status"] == "Rejected"
            for doc in documents
        ),

        "needs_correction": sum(
            doc["verification_status"] == "Needs Correction"
            for doc in documents
        )
    }


# =====================================
# GET COMPLETE DOCUMENT INFORMATION
# =====================================

def get_document_information(client, document_id):

    try:

        document_response = (

            client.table("documents")

            .select("*")

            .eq("document_id", document_id)

            .single()

            .execute()

        )

        document = document_response.data

        if not document:

            return {
                "success": False,
                "message": "Document not found."
            }

        application_response = (

            client.table("applications")

            .select("*")

            .eq(
                "application_id",
                document["application_id"]
            )

            .single()

            .execute()

        )

        application = application_response.data

        student_response = (

            client.table("profiles")

            .select("id, full_name, email")

            .eq("id", application["student_id"])

            .single()

            .execute()

        )

        student = student_response.data

        course_response = (

            client.table("courses")

            .select("*")

            .eq("course_id", application["course_id"])

            .single()

            .execute()

        )

        course = course_response.data

        return {

            "success": True,

            "document": document,

            "application": application,

            "student": student,

            "course": course
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# DOWNLOAD DOCUMENT FOR REVIEW
# =====================================

def download_review_document(client, document_id):

    try:

        response = (

            client.table("documents")

            .select("file_path, file_name")

            .eq("document_id", document_id)

            .single()

            .execute()

        )

        document = response.data

        if not document:

            return {
                "success": False,
                "message": "Document not found."
            }

        result = download_document(
            client,
            document["file_path"]
        )

        if not result["success"]:

            return result

        return {

            "success": True,

            "data": result["data"],

            "file_name": document["file_name"]
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# SUBMIT HUMAN DOCUMENT REVIEW
# =====================================

def submit_document_review(
    client,
    document_id,
    decision,
    remarks
):

    allowed_decisions = [

        "Verified",

        "Rejected",

        "Needs Correction"
    ]

    if decision not in allowed_decisions:

        return {
            "success": False,
            "message": "Invalid verification decision."
        }

    if not remarks or not remarks.strip():

        return {
            "success": False,
            "message": "Verification remarks are required."
        }

    if len(remarks) > 2000:

        return {
            "success": False,
            "message": "Remarks must not exceed 2000 characters."
        }

    try:

        # CHECK WHETHER DOCUMENT IS ACTIVE

        response = (

            client.table("documents")

            .select("is_superseded")

            .eq("document_id", document_id)

            .single()

            .execute()

        )

        document = response.data

        if not document:

            return {
                "success": False,
                "message": "Document not found."
            }

        if document.get("is_superseded"):

            return {
                "success": False,
                "message":
                    "This document has been replaced. "
                    "Please review the active document."
            }

        # SUBMIT SECURE HUMAN REVIEW

        client.rpc(

            "review_document",

            {
                "p_document_id": document_id,

                "p_decision": decision,

                "p_remarks": remarks.strip()
            }

        ).execute()

        return {

            "success": True,

            "message":
                "Document verification submitted successfully."
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# GET VERIFICATION HISTORY
# =====================================

def get_verification_history(client, document_id):

    try:

        response = (

            client.table("verification_results")

            .select("*")

            .eq("document_id", document_id)

            .order("verified_at", desc=True)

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
