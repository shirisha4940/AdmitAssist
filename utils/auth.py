import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def get_client():
    return create_client(
        os.environ["SUPABASE_URL"],
        os.environ["SUPABASE_KEY"]
    )


# Student registration
def register_user(full_name, email, password):
    try:
        client = get_client()

        response = client.auth.sign_up({
            "email": email.strip(),
            "password": password,
            "options": {
                "data": {
                    "full_name": full_name.strip()
                }
            }
        })

        if response.user:
            return {
                "success": True,
                "message": "Check your email to confirm registration."
            }

        return {
            "success": False,
            "message": "Registration failed."
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }


# User login
def login_user(email, password):
    try:
        client = get_client()

        response = client.auth.sign_in_with_password({
            "email": email.strip(),
            "password": password
        })

        user = response.user

        if not user or not response.session:
            return {
                "success": False,
                "message": "Invalid login."
            }

        profile = (
            client.table("profiles")
            .select("*")
            .eq("id", user.id)
            .single()
            .execute()
        )

        return {
            "success": True,
            "message": "Login successful!",
            "user_id": user.id,
            "email": user.email,
            "full_name": profile.data["full_name"],
            "role": profile.data["role"],
            "client": client
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }


# User logout
def logout_user(client):
    try:
        client.auth.sign_out()

        return {
            "success": True,
            "message": "Logged out successfully!"
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }