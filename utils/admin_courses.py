
import math
from uuid import uuid4
from urllib.parse import urlparse

from utils.courses import get_all_courses


# =====================================
# VALIDATE COURSE INFORMATION
# =====================================

def validate_course(data):

    required_fields = [
        "college",
        "location",
        "course",
        "eligibility",
        "source_url"
    ]

    for field in required_fields:

        if not str(data.get(field) or "").strip():

            return {
                "success": False,
                "message": f"{field} is required."
            }

    url = urlparse(data["source_url"].strip())

    if (
        url.scheme != "https"
        or url.hostname not in [
            "chanakyauniversity.edu.in",
            "www.chanakyauniversity.edu.in"
        ]
    ):

        return {
            "success": False,
            "message": (
                "Enter a valid official Chanakya "
                "University HTTPS source URL."
            )
        }

    annual_fee = data.get("annual_fee")

    if annual_fee is not None:

        try:

            fee = float(annual_fee)

            if not math.isfinite(fee) or fee < 0:

                raise ValueError()

        except (ValueError, TypeError):

            return {
                "success": False,
                "message": "Enter a valid annual fee."
            }

    return {"success": True}


# =====================================
# GENERATE UNIQUE COURSE ID
# =====================================

def generate_course_id():

    return "CU-" + uuid4().hex[:12].upper()


# =====================================
# PREPARE COURSE INFORMATION
# =====================================

def prepare_course_data(data):

    return {

        "college": data["college"].strip(),

        "location": data["location"].strip(),

        "course": data["course"].strip(),

        "eligibility": data["eligibility"].strip(),

        "source_url": data["source_url"].strip(),

        "duration": (
            str(data.get("duration") or "").strip()
            or None
        ),

        "annual_fee": data.get("annual_fee"),

        "eligibility_verified": False
    }


# =====================================
# ADD NEW COURSE
# =====================================

def add_course(client, data):

    try:

        validation = validate_course(data)

        if not validation["success"]:

            return validation

        course_data = prepare_course_data(data)

        course_data["course_id"] = generate_course_id()

        response = (
            client.table("courses")
            .insert(course_data)
            .execute()
        )

        if not response.data:

            return {
                "success": False,
                "message": "Course could not be added."
            }

        return {

            "success": True,

            "message": "Course added successfully!",

            "data": response.data[0]
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# UPDATE EXISTING COURSE
# =====================================

def update_course(client, course_id, data):

    try:

        validation = validate_course(data)

        if not validation["success"]:

            return validation

        course_data = prepare_course_data(data)

        response = (
            client.table("courses")
            .update(course_data)
            .eq("course_id", course_id)
            .execute()
        )

        if not response.data:

            return {
                "success": False,
                "message": (
                    "Course not found or "
                    "permission denied."
                )
            }

        return {

            "success": True,

            "message": "Course updated successfully!",

            "data": response.data[0]
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# UPDATE ELIGIBILITY VERIFICATION
# =====================================

def update_course_verification(
    client,
    course_id,
    verified,
    source_confirmed=False
):

    try:

        if verified and not source_confirmed:

            return {
                "success": False,
                "message": (
                    "Confirm the official eligibility "
                    "source before marking it verified."
                )
            }

        response = (
            client.table("courses")
            .update({
                "eligibility_verified": bool(verified)
            })
            .eq("course_id", course_id)
            .execute()
        )

        if not response.data:

            return {
                "success": False,
                "message": (
                    "Course not found or "
                    "permission denied."
                )
            }

        return {

            "success": True,

            "message": (
                "Course verification status "
                "updated successfully!"
            )
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# COURSE MANAGEMENT STATISTICS
# =====================================

def get_course_management_summary(client):

    result = get_all_courses(client)

    if not result["success"]:

        return result

    courses = result["data"]

    verified = sum(
        1 for course in courses
        if course.get("eligibility_verified")
    )

    fee_available = sum(
        1 for course in courses
        if course.get("annual_fee") is not None
    )

    return {

        "success": True,

        "total_courses": len(courses),

        "verified_courses": verified,

        "unverified_courses": len(courses) - verified,

        "fee_available": fee_available
    }
