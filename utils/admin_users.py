
from uuid import UUID


# =====================================
# RETRIEVE ALL USERS
# =====================================

def get_all_users(client):

    try:

        users = []
        page_size = 500
        offset = 0

        while True:

            response = (
                client.table("profiles")
                .select("*")
                .order("created_at", desc=True)
                .order("id")
                .range(offset, offset + page_size - 1)
                .execute()
            )

            records = response.data or []

            users.extend(records)

            if len(records) < page_size:

                break

            offset += page_size

        return {
            "success": True,
            "data": users
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e),
            "data": []
        }


# =====================================
# RETRIEVE USER DETAILS
# =====================================

def get_user_details(client, user_id):

    try:

        response = (
            client.table("profiles")
            .select("*")
            .eq("id", user_id)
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
# USER MANAGEMENT STATISTICS
# =====================================

def get_user_summary(client):

    result = get_all_users(client)

    if not result["success"]:

        return result

    users = result["data"]

    students = sum(
        1 for user in users
        if user["role"] == "student"
    )

    counsellors = sum(
        1 for user in users
        if user["role"] == "counsellor"
    )

    admins = sum(
        1 for user in users
        if user["role"] == "admin"
    )

    return {

        "success": True,

        "total_users": len(users),

        "total_students": students,

        "total_counsellors": counsellors,

        "total_admins": admins
    }


# =====================================
# RETRIEVE USER APPLICATIONS
# =====================================

def get_user_application_count(client, user_id):

    try:

        response = (
            client.table("applications")
            .select("*", count="exact", head=True)
            .eq("student_id", user_id)
            .execute()
        )

        if response.count is None:

            raise RuntimeError(
                "Application count unavailable."
            )

        return {
            "success": True,
            "count": response.count
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# SECURE USER ROLE UPDATE
# =====================================

def update_user_role(
    client,
    user_id,
    new_role
):

    try:

        user_id = str(UUID(str(user_id)))

        if new_role not in [
            "student",
            "counsellor"
        ]:

            return {
                "success": False,
                "message": (
                    "Invalid or restricted user role."
                )
            }

        # CALL SECURE SUPABASE FUNCTION

        client.rpc(
            "update_user_role",
            {
                "p_user_id": user_id,
                "p_new_role": new_role
            }
        ).execute()

        return {

            "success": True,

            "message": (
                f"User role updated successfully "
                f"to {new_role.title()}."
            )
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# =====================================
# SEARCH AND FILTER USERS
# =====================================

def filter_users(
    users,
    search="",
    role_filter="All Roles"
):

    filtered_users = []

    search = search.strip().lower()

    for user in users:

        searchable_text = (
            str(user.get("full_name") or "")
            + " "
            + str(user.get("email") or "")
            + " "
            + str(user.get("id") or "")
        ).lower()

        if search not in searchable_text:

            continue

        if role_filter != "All Roles":

            if user["role"] != role_filter.lower():

                continue

        filtered_users.append(user)

    return filtered_users
