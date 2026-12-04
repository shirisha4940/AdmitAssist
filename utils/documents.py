
from uuid import uuid4
from pathlib import Path

import fitz

from utils.applications import get_application_details


BUCKET_NAME = "admission-documents"

MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_TYPES = {
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png"
}

DOCUMENT_TYPES = [
    "10th Marks Card",
    "12th / PUC Marks Card",
    "Transfer Certificate",
    "Diploma Certificate",
    "Other Supporting Document"
]


# =====================================
# VALIDATE DOCUMENT
# =====================================

def validate_document(file_name, file_data):

    extension = Path(file_name).suffix.lower()

    if extension not in ALLOWED_TYPES:

        return {
            "success": False,
            "message": "Only PDF, JPG, JPEG and PNG files are allowed."
        }

    if not file_data:

        return {
            "success": False,
            "message": "The uploaded file is empty."
        }

    if len(file_data) > MAX_FILE_SIZE:

        return {
            "success": False,
            "message": "File size must not exceed 5 MB."
        }

    # CHECK FILE CONTENT

    try:

        if extension == ".pdf":

            with fitz.open(
                stream=file_data,
                filetype="pdf"
            ) as document:

                if document.needs_pass:
                    raise ValueError("Password protected PDF.")

                if document.page_count == 0:
                    raise ValueError("Empty PDF.")

        else:

            if extension == ".png":

                if not file_data.startswith(
                    b"\x89PNG\r\n\x1a\n"
                ):
                    raise ValueError("Invalid PNG file.")

            elif extension in [".jpg", ".jpeg"]:

                if not file_data.startswith(b"\xff\xd8\xff"):
                    raise ValueError("Invalid JPEG file.")

            image = fitz.Pixmap(file_data)

            if image.width <= 0 or image.height <= 0:
                raise ValueError("Invalid image.")

    except Exception:

        return {
            "success": False,
            "message": (
                "The document is damaged, password protected "
                "or does not match the selected file type."
            )
        }

    return {
        "success": True,
        "extension": extension,
        "mime_type": ALLOWED_TYPES[extension]
    }


# =====================================
# UPLOAD DOCUMENT
# =====================================

def upload_document(
    client,
    student_id,
    application_id,
    document_type,
    uploaded_file
):

    file_path = None
    storage_uploaded = False

    try:

        if document_type not in DOCUMENT_TYPES:

            return {
                "success": False,
                "message": "Invalid document type."
            }

        application = get_application_details(
            client,
            application_id,
            student_id
        )

        if not application["success"]:

            return {
                "success": False,
                "message": "Application not found."
            }

        if application["data"]["status"] not in [
            "Pending",
            "Under Review"
        ]:

            return {
                "success": False,
                "message": (
                    "Documents cannot be uploaded "
                    "for this application status."
                )
            }

        file_name = Path(uploaded_file.name).name

        file_data = uploaded_file.getvalue()

        validation = validate_document(
            file_name,
            file_data
        )

        if not validation["success"]:
            return validation

        unique_name = (
            f"{uuid4().hex}"
            f"{validation['extension']}"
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
                "content-type": validation["mime_type"],
                "upsert": "false"
            }
        )

        storage_uploaded = True

        # SAVE DOCUMENT INFORMATION

        document_data = {
            "application_id": application_id,
            "document_type": document_type,
            "file_name": file_name,
            "file_path": file_path
        }

        response = (
            client.table("documents")
            .insert(document_data)
            .execute()
        )

        if response.data:

            return {
                "success": True,
                "message": "Document uploaded successfully!",
                "data": response.data[0]
            }

        return {
            "success": False,
            "message": (
                "File uploaded, but the database record "
                "could not be confirmed."
            ),
            "file_path": file_path
        }

    except Exception as e:

        return {
            "success": False,
            "message": (
                "File uploaded, but document registration failed."
                if storage_uploaded
                else "Document upload could not be completed."
            ),
            "error": str(e),
            "file_path": file_path
        }


# =====================================
# GET APPLICATION DOCUMENTS
# =====================================

def get_application_documents(client, application_id):

    try:

        response = (
            client.table("documents")
            .select("*")
            .eq("application_id", application_id)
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
# DOWNLOAD PRIVATE DOCUMENT
# =====================================

def download_document(client, file_path):

    try:

        file_data = (
            client.storage
            .from_(BUCKET_NAME)
            .download(file_path)
        )

        return {
            "success": True,
            "data": file_data
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e),
            "data": None
        }
