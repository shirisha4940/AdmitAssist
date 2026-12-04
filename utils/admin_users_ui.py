
import streamlit as st
import pandas as pd

from utils.admin_users import (
    get_all_users,
    get_user_application_count,
    update_user_role,
    filter_users
)


# =====================================
# MANAGE USERS INTERFACE
# =====================================

def show_manage_users(client, user):

    if user["role"] != "admin":

        st.error("Access denied.")
        return

    st.title("Manage Users")

    st.write(
        "Monitor registered accounts and "
        "securely manage user roles."
    )

    if "admin_user_success" in st.session_state:

        st.success(
            st.session_state.pop("admin_user_success")
        )

    # =====================================
    # RETRIEVE USERS
    # =====================================

    with st.spinner("Loading user accounts..."):

        result = get_all_users(client)

    if not result["success"]:

        st.error("Unable to retrieve users.")
        st.error(result["message"])
        return

    users = result["data"]

    students = sum(
        1 for account in users
        if account["role"] == "student"
    )

    counsellors = sum(
        1 for account in users
        if account["role"] == "counsellor"
    )

    admins = sum(
        1 for account in users
        if account["role"] == "admin"
    )

    # =====================================
    # USER STATISTICS
    # =====================================

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Users", len(users))

    col2.metric("Students", students)

    col3.metric("Counsellors", counsellors)

    col4.metric("Administrators", admins)

    st.divider()

    # =====================================
    # USER MANAGEMENT TABS
    # =====================================

    directory_tab, role_tab = st.tabs([

        "User Directory",

        "Manage User Roles"
    ])

    # =====================================
    # USER DIRECTORY
    # =====================================

    with directory_tab:

        st.subheader("Registered Users")

        col1, col2 = st.columns([2, 1])

        with col1:

            search = st.text_input(
                "Search Users",
                placeholder="Enter name, email or user ID",
                key="admin_user_search"
            )

        with col2:

            role_filter = st.selectbox(
                "Filter by Role",
                [
                    "All Roles",
                    "Student",
                    "Counsellor",
                    "Admin"
                ]
            )

        filtered = filter_users(
            users,
            search,
            role_filter
        )

        st.caption(
            f"Showing {len(filtered)} "
            f"of {len(users)} users"
        )

        rows = []

        for account in filtered:

            rows.append({

                "Full Name": account["full_name"],

                "Email": account["email"],

                "Role": account["role"].title(),

                "Registered Date": str(
                    account.get("created_at") or ""
                )[:10]
            })

        if rows:

            st.dataframe(
                pd.DataFrame(rows),
                hide_index=True,
                use_container_width=True
            )

        else:

            st.info("No matching users found.")

        # =====================================
        # INDIVIDUAL USER DETAILS
        # =====================================

        st.subheader("User Account Details")

        if filtered:

            options = {

                f"{account['full_name']} | "
                f"{account['email']}": account

                for account in filtered
            }

            selected = st.selectbox(
                "Select User",
                list(options.keys()),
                key="admin_user_details_selection"
            )

            account = options[selected]

            with st.container(border=True):

                col1, col2 = st.columns(2)

                with col1:

                    st.write(
                        "**Full Name:**",
                        account["full_name"]
                    )

                    st.write(
                        "**Email:**",
                        account["email"]
                    )

                    st.write(
                        "**Role:**",
                        account["role"].title()
                    )

                with col2:

                    st.write(
                        "**Phone:**",
                        account.get("phone")
                        or "Not provided"
                    )

                    st.write(
                        "**Registered Date:**",
                        str(
                            account.get("created_at") or ""
                        )[:10]
                    )

                st.write("**User ID:**")

                st.code(
                    account["id"],
                    language=None
                )

                if account["role"] == "student":

                    application_result = (
                        get_user_application_count(
                            client,
                            account["id"]
                        )
                    )

                    if application_result["success"]:

                        st.metric(
                            "Submitted Applications",
                            application_result["count"]
                        )

                    else:

                        st.warning(
                            "Application count unavailable."
                        )

                if account["role"] == "admin":

                    st.info(
                        "This is a protected "
                        "administrator account."
                    )

    # =====================================
    # MANAGE USER ROLES
    # =====================================

    with role_tab:

        st.subheader("Secure Role Management")

        st.info(
            "Administrators can assign student "
            "or counsellor roles to eligible accounts."
        )

        st.warning(
            "Counsellor accounts can access student "
            "applications and admission documents. "
            "Assign this role only to authorised users."
        )

        manageable_users = [

            account for account in users

            if account["role"] != "admin"

            and account["id"] != user["user_id"]
        ]

        if not manageable_users:

            st.info(
                "No eligible accounts available "
                "for role management."
            )

        else:

            options = {

                f"{account['full_name']} | "
                f"{account['email']}": account

                for account in manageable_users
            }

            selected = st.selectbox(
                "Select Account to Manage",
                list(options.keys()),
                key="admin_manage_role_selection"
            )

            account = options[selected]

            current_role = account["role"]

            st.write(
                "**Selected User:**",
                account["full_name"]
            )

            st.write(
                "**Email:**",
                account["email"]
            )

            st.write(
                "**Current Role:**",
                current_role.title()
            )

            application_result = (
                get_user_application_count(
                    client,
                    account["id"]
                )
            )

            can_update = application_result["success"]

            if application_result["success"]:

                application_count = (
                    application_result["count"]
                )

                st.metric(
                    "Existing Applications",
                    application_count
                )

                if (
                    current_role == "student"
                    and application_count > 0
                ):

                    can_update = False

                    st.warning(
                        "Students with existing applications "
                        "cannot be converted to counsellors."
                    )

            else:

                st.error(
                    "Unable to check existing applications."
                )

            if can_update:

                with st.form(
                    f"manage_role_{account['id']}"
                ):

                    new_role = st.selectbox(
                        "Assign New Role",
                        ["student", "counsellor"],
                        index=(
                            0 if current_role == "student"
                            else 1
                        ),
                        format_func=lambda role: role.title()
                    )

                    confirmed = st.checkbox(
                        "I confirm that this user is "
                        "authorised to receive the selected role."
                    )

                    submitted = st.form_submit_button(
                        "Update User Role"
                    )

                    if submitted:

                        if new_role == current_role:

                            st.info(
                                "The user already has "
                                "the selected role."
                            )

                        elif not confirmed:

                            st.warning(
                                "Please confirm the role change."
                            )

                        else:

                            with st.spinner(
                                "Updating user role..."
                            ):

                                response = update_user_role(
                                    client=client,
                                    user_id=account["id"],
                                    new_role=new_role
                                )

                            if response["success"]:

                                st.session_state.admin_user_success = (
                                    response["message"]
                                )

                                st.rerun()

                            else:

                                st.error(response["message"])

        st.caption(
            "Affected users should sign out and sign "
            "in again after a role change."
        )

    st.divider()

    st.caption(
        "AdmitAssist Administration Portal | "
        "Independent Academic Project"
    )
