def get_all_courses(client):
    try:
        response = (
            client.table("courses")
            .select("*")
            .order("course")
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


def get_course_details(client, course_id):
    try:
        response = (
            client.table("courses")
            .select("*")
            .eq("course_id", course_id)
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