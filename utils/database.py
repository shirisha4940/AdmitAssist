import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase credentials are missing!")

supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)

if __name__ == "__main__":
    try:
        response = (
            supabase.table("courses")
            .select("*", count="exact")
            .execute()
        )

        print("=" * 50)
        print("ADMITASSIST - DATABASE CONNECTION")
        print("=" * 50)

        print("Supabase connected successfully!")
        print("Courses table is accessible.")
        print("Total course records:", response.count)

    except Exception as e:
        print("Database connection failed!")
        print("Error:", e)