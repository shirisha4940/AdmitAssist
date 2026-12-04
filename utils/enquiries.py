
# =====================================
# ENQUIRY CATEGORIES
# =====================================

ENQUIRY_CATEGORIES = [
    "Course Information",
    "Eligibility",
    "Application Status",
    "Document Verification",
    "Fees and Scholarships",
    "AI Counselling Escalation",
    "Other"
]


# =====================================
# SUBMIT STUDENT ENQUIRY
# =====================================

def submit_enquiry(
    client,
    student_id,
    subject,
    category,
    message
):

    if not subject or not subject.strip():
        return {
            "success": False,
            "message": "Please enter a subject."
        }

    if not message or not message.strip():
        return {
            "success": False,
            "message": "Please enter your enquiry."
        }

    if category not in ENQUIRY_CATEGORIES:
        return {
            "success": False,
            "message": "Invalid enquiry category."
        }

    if len(subject.strip()) > 200:
        return {
            "success": False,
            "message": "Subject cannot exceed 200 characters."
        }

    if len(message.strip()) > 4000:
        return {
            "success": False,
            "message": "Message cannot exceed 4000 characters."
        }

    try:

        response = (
            client.table("student_enquiries")
            .insert({
                "student_id": student_id,
                "subject": subject.strip(),
                "category": category,
                "message": message.strip()
            })
            .execute()
        )

        return {
            "success": True,
            "message": "Enquiry submitted successfully!",
            "data": response.data
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# RETRIEVE STUDENT'S OWN ENQUIRIES
# =====================================

def get_student_enquiries(client, student_id):

    try:

        response = (
            client.table("student_enquiries")
            .select("*")
            .eq("student_id", student_id)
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
# RETRIEVE ALL ENQUIRIES FOR COUNSELLOR
# =====================================

def get_all_enquiries(client):

    try:

        response = (
            client.table("student_enquiries")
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
# RETRIEVE ENQUIRY DETAILS
# =====================================

def get_enquiry_details(client, enquiry_id):

    try:

        response = (
            client.table("student_enquiries")
            .select("*")
            .eq("enquiry_id", enquiry_id)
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
            "message": str(e)
        }


# =====================================
# ENQUIRY SUMMARY
# =====================================

def get_enquiry_summary(client, student_id=None):

    if student_id is not None:

        result = get_student_enquiries(
            client,
            student_id
        )

    else:

        result = get_all_enquiries(client)

    if not result["success"]:
        return result

    enquiries = result["data"]

    return {
        "success": True,

        "total": len(enquiries),

        "open": sum(
            enquiry["status"] == "Open"
            for enquiry in enquiries
        ),

        "in_progress": sum(
            enquiry["status"] == "In Progress"
            for enquiry in enquiries
        ),

        "resolved": sum(
            enquiry["status"] == "Resolved"
            for enquiry in enquiries
        )
    }


# =====================================
# COUNSELLOR RESPONSE
# =====================================

def respond_to_enquiry(
    client,
    enquiry_id,
    response,
    status
):

    if status not in [
        "In Progress",
        "Resolved"
    ]:

        return {
            "success": False,
            "message": "Invalid enquiry status."
        }

    if not response or not response.strip():

        return {
            "success": False,
            "message": "Please enter a response."
        }

    if len(response.strip()) > 4000:

        return {
            "success": False,
            "message": "Response cannot exceed 4000 characters."
        }

    try:

        client.rpc(
            "respond_to_enquiry",
            {
                "p_enquiry_id": enquiry_id,
                "p_response": response.strip(),
                "p_status": status
            }
        ).execute()

        return {
            "success": True,
            "message": "Counsellor response saved successfully!"
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }
