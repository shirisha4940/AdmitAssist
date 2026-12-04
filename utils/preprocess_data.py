import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

input_path = BASE_DIR / "data" / "raw" / "courses.csv"
output_path = BASE_DIR / "data" / "processed" / "courses_cleaned.csv"

try:
    df = pd.read_csv(input_path)

    print("=" * 50)
    print("ADMITASSIST - DATA PREPROCESSING")
    print("=" * 50)

    print("\nOriginal records:", len(df))

    # Clean column names
    df.columns = df.columns.str.strip().str.lower()

    # Remove unnecessary spaces
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].str.strip()
        df[column] = df[column].replace("", pd.NA)

    # Remove duplicate records
    df = df.drop_duplicates()

    # Remove incomplete records
    df = df.dropna()

    # Add unique course IDs
    df.insert(
        0,
        "course_id",
        [f"CU{i:03d}" for i in range(1, len(df) + 1)]
    )

    # Create output directory
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Save cleaned dataset
    df.to_csv(output_path, index=False)

    print("Cleaned records:", len(df))
    print("Missing values:", df.isnull().sum().sum())
    print("Duplicate records:", df.duplicated().sum())

    print("\nCleaned dataset:")
    print(df[["course_id", "course"]].to_string(index=False))

    print("\nFile saved:", output_path)
    print("\nData preprocessing completed successfully!")

except Exception as e:
    print("Error:", e)