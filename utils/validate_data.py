import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
file_path = BASE_DIR / "data" / "raw" / "courses.csv"

try:
    df = pd.read_csv(file_path)

    print("=" * 50)
    print("ADMITASSIST - DATA VALIDATION")
    print("=" * 50)

    print("\nDataset loaded successfully!")

    print("\nTotal records:", len(df))
    print("Total columns:", len(df.columns))

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate records:", df.duplicated().sum())

    print("\nAvailable courses:")
    print(df["course"].to_string(index=False))

    required_columns = [
        "college",
        "location",
        "course",
        "eligibility",
        "source_url"
    ]

    if (
        all(col in df.columns for col in required_columns)
        and not df.empty
        and df.isnull().sum().sum() == 0
        and df.duplicated().sum() == 0
    ):
        print("\nData validation completed successfully!")
    else:
        print("\nDataset requires corrections.")

except Exception as e:
    print("Error:", e)