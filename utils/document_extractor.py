
import fitz
from pathlib import Path


def extract_document_text(file_data, file_name):

    extension = Path(file_name).suffix.lower()

    try:

        if extension == ".pdf":

            extracted_text = []

            with fitz.open(
                stream=file_data,
                filetype="pdf"
            ) as document:

                if document.needs_pass:

                    return {
                        "success": False,
                        "message": "Password protected document.",
                        "requires_human_review": True
                    }

                page_count = document.page_count

                for page in document:

                    text = page.get_text("text")

                    extracted_text.append(text)

            full_text = "\n".join(extracted_text).strip()

            if not full_text:

                return {
                    "success": False,
                    "message": (
                        "No readable text found. "
                        "OCR or manual review is required."
                    ),
                    "requires_human_review": True
                }

            return {
                "success": True,
                "file_name": file_name,
                "page_count": page_count,
                "text": full_text,
                "message": "Document text extracted successfully.",
                "requires_human_review": True
            }

        elif extension in [".jpg", ".jpeg", ".png"]:

            return {
                "success": False,
                "message": (
                    "Image document detected. "
                    "OCR or manual review is required."
                ),
                "requires_human_review": True
            }

        else:

            return {
                "success": False,
                "message": "Unsupported document format.",
                "requires_human_review": True
            }

    except Exception:

        return {
            "success": False,
            "message": "Unable to extract document text.",
            "requires_human_review": True
        }
