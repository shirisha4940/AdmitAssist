
from utils.applications import get_student_applications
from utils.courses import get_all_courses


STATUS_MESSAGES = {
    "Pending": (
        "Your application has been submitted "
        "and is awaiting review."
    ),

    "Under Review": (
        "Your application is currently "
        "being reviewed by a counsellor."
    ),

    "Approved": (
        "Your application has been approved "
        "within the AdmitAssist academic project."
    ),

    "Rejected": (
        "Your application has been rejected. "
        "Please check the counsellor remarks."
    )
}


def application_tracking_agent(client, student_id):

    try:

        # RETRIEVE STUDENT APPLICATIONS

        result = get_student_applications(
            client,
            student_id
        )

        if not result["success"]:

            return {
                "success": False,
                "agent_name": "Application Tracking Agent",
                "message": "Unable to retrieve applications.",
                "requires_human_review": True
            }

        applications = result["data"]

        if not applications:

            return {
                "success": True,
                "agent_name": "Application Tracking Agent",
                "response": (
                    "You have not submitted any admission "
                    "applications yet. Please visit the "
                    "Submit Application page."
                ),
                "total_applications": 0,
                "requires_human_review": False
            }

        # RETRIEVE COURSE INFORMATION

        course_result = get_all_courses(client)

        courses = {}

        if course_result["success"]:

            courses = {
                course["course_id"]: course["course"]
                for course in course_result["data"]
            }

        # GENERATE APPLICATION SUMMARY

        pending = 0
        under_review = 0
        approved = 0
        rejected = 0

        response_lines = [
            "## Your Application Status",
            "",
            f"Total Applications: {len(applications)}",
            ""
        ]

        for index, application in enumerate(
            applications,
            start=1
        ):

            status = application.get(
                "status",
                "Unknown"
            )

            if status == "Pending":
                pending += 1

            elif status == "Under Review":
                under_review += 1

            elif status == "Approved":
                approved += 1

            elif status == "Rejected":
                rejected += 1

            course_name = courses.get(
                application["course_id"],
                application["course_id"]
            )

            status_message = STATUS_MESSAGES.get(
                status,
                "Please contact a counsellor for assistance."
            )

            submitted_date = str(
                application.get("submitted_at", "")
            )[:10]

            response_lines.extend([
                f"### Application {index}",
                "",
                f"**Programme:** {course_name}",
                "",
                f"**Application ID:** {application['application_id']}",
                "",
                f"**Status:** {status}",
                "",
                f"**Submitted On:** {submitted_date}",
                "",
                f"**Update:** {status_message}",
                ""
            ])

            remarks = application.get("remarks")

            if remarks:

                response_lines.extend([
                    f"**Counsellor Remarks:** {remarks}",
                    ""
                ])

            response_lines.append("---")

        response_lines.extend([
            "",
            "## Application Summary",
            "",
            f"- Pending: {pending}",
            f"- Under Review: {under_review}",
            f"- Approved: {approved}",
            f"- Rejected: {rejected}",
            "",
            "These statuses belong to the AdmitAssist "
            "academic project and do not represent "
            "official university admission decisions."
        ])

        return {
            "success": True,
            "agent_name": "Application Tracking Agent",
            "response": "\n".join(response_lines),
            "total_applications": len(applications),
            "pending": pending,
            "under_review": under_review,
            "approved": approved,
            "rejected": rejected,
            "requires_human_review": False
        }

    except Exception:

        return {
            "success": False,
            "agent_name": "Application Tracking Agent",
            "message": "Application tracking failed.",
            "requires_human_review": True
        }
