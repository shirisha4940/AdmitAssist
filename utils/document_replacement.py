
from pathlib import Path
from uuid import uuid4
import re


BUCKET_NAME = "admission-documents"

MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_TYPES = {
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png"
}


# =====================================
# GET DOCUMENTS REQUIRING CORRECTION
# =====================================

def get_replaceable_documents(client, application_id):

    try:

        response = (

            client.table("documents")

            .select("*")

            .eq("application_id", application_id)

            .eq("is_superseded", False)

            .in_(
                "verification_status",
                ["Rejected", "Needs Correction"]
            )

            .execute()

        )

        return {
            "success": True,
            "data": response.data or []
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to retrieve documents.",
            "data": []
        }


# =====================================
# VALIDATE REPLACEMENT FILE
# =====================================

def validate_replacement_file(file_name, file_data):

    extension = Path(file_name).suffix.lower()

    if extension not in ALLOWED_TYPES:

        return {
            "success": False,
            "message": "Only PDF, JPG, JPEG and PNG files are allowed."
        }

    if not file_data:

        return {
            "success": False,
            "message": "The selected file is empty."
        }

    if len(file_data) > MAX_FILE_SIZE:

        return {
            "success": False,
            "message": "File size must not exceed 5 MB."
        }

    valid_signature = False

    if extension == ".pdf":

        valid_signature = file_data.startswith(b"%PDF-")

    elif extension in [".jpg", ".jpeg"]:

        valid_signature = file_data.startswith(b"\xff\xd8\xff")

    elif extension == ".png":

        valid_signature = file_data.startswith(
            b"\x89PNG\r\n\x1a\n"
        )

    if not valid_signature:

        return {
            "success": False,
            "message": "File content does not match its extension."
        }

    return {
        "success": True,
        "extension": extension,
        "content_type": ALLOWED_TYPES[extension]
    }


# =====================================
# UPLOAD REPLACEMENT DOCUMENT
# =====================================

def replace_document(
    client,
    student_id,
    old_document_id,
    file_name,
    file_data
):

    validation = validate_replacement_file(
        file_name,
        file_data
    )

    if not validation["success"]:

        return validation

    uploaded = False

    try:

        # RETRIEVE ORIGINAL DOCUMENT

        response = (

            client.table("documents")

            .select("*")

            .eq("document_id", old_document_id)

            .single()

            .execute()

        )

        old_document = response.data

        if not old_document:

            return {
                "success": False,
                "message": "Original document not found."
            }

        if old_document.get("is_superseded"):

            return {
                "success": False,
                "message": "This document has already been replaced."
            }

        if old_document["verification_status"] not in [
            "Rejected",
            "Needs Correction"
        ]:

            return {
                "success": False,
                "message": "This document does not require replacement."
            }

        application_id = old_document["application_id"]

        # VALIDATE APPLICATION OWNERSHIP

        application_response = (

            client.table("applications")

            .select("*")

            .eq("application_id", application_id)

            .eq("student_id", student_id)

            .single()

            .execute()

        )

        application = application_response.data

        if not application:

            return {
                "success": False,
                "message": "Application not found."
            }

        if application["status"] not in [
            "Pending",
            "Under Review"
        ]:

            return {
                "success": False,
                "message": "Finalised applications cannot be modified."
            }

        # GENERATE SAFE FILE NAME

        original_name = Path(file_name).name

        safe_name = re.sub(
            r"[^a-zA-Z0-9._-]",
            "_",
            original_name
        )[:200]

        unique_name = (
            f"{uuid4().hex}_{safe_name}"
        )

        file_path = (
            f"{student_id}/"
            f"{application_id}/"
            f"{unique_name}"
        )

        # UPLOAD TO PRIVATE STORAGE

        client.storage.from_(BUCKET_NAME).upload(

            path=file_path,

            file=file_data,

            file_options={
                "content-type": validation["content_type"],
                "upsert": "false"
            }

        )

        uploaded = True

        # CALL SECURE DATABASE FUNCTION

        replacement_response = client.rpc(

            "replace_document",

            {
                "p_old_document_id": old_document_id,
                "p_file_name": safe_name,
                "p_file_path": file_path
            }

        ).execute()

        return {

            "success": True,

            "message":
                "Replacement document uploaded successfully. "
                "It is awaiting counsellor verification.",

            "document_id": replacement_response.data

        }

    except Exception:

        if uploaded:

            message = (
                "The file was uploaded, but replacement "
                "registration could not be confirmed. "
                "Refresh your documents before retrying."
            )

        else:

            message = (
                "Unable to upload the replacement document."
            )

        return {
            "success": False,
            "message": message
        }
