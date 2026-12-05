
# ============================================
# PROJECT: European Bank Customer Churn Analysis
# TASK: Data Loading, Inspection & Cleaning
# ============================================

import pandas as pd
import numpy as np
from pathlib import Path

# 1. Define file paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "Dataset" / "European_Bank.csv"
OUTPUT_DIR = BASE_DIR / "Dataset" / "cleaned"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 2. Load dataset
df = pd.read_csv(INPUT_FILE)

print("\n========== DATASET INFORMATION ==========")

print("Dataset Shape:", df.shape)
print("\nFirst 5 Records:")
print(df.head())

print("\nColumn Information:")
print(df.info())

# 3. Check missing values
print("\n========== MISSING VALUES ==========")

print(df.isnull().sum())

# 4. Check duplicate records
print("\n========== DUPLICATE CHECK ==========")

print("Duplicate Rows:", df.duplicated().sum())

print("Duplicate Customer IDs:",
      df["CustomerId"].duplicated().sum())

# 5. Check unique values
print("\n========== UNIQUE VALUES ==========")

print("Countries:", df["Geography"].unique())
print("Gender:", df["Gender"].unique())
print("Exited:", df["Exited"].unique())

# 6. Validate binary columns
binary_columns = [
    "HasCrCard",
    "IsActiveMember",
    "Exited"
]

for col in binary_columns:
    print(f"{col} values:", sorted(df[col].dropna().unique()))

# 7. Validate ranges
print("\n========== RANGE VALIDATION ==========")

print("Credit Score:", df["CreditScore"].min(),
      "-", df["CreditScore"].max())

print("Age:", df["Age"].min(), "-", df["Age"].max())

print("Tenure:", df["Tenure"].min(),
      "-", df["Tenure"].max())

print("Balance:", df["Balance"].min(),
      "-", df["Balance"].max())

print("Products:", sorted(df["NumOfProducts"].unique()))

# 8. Check invalid values
print("\n========== INVALID VALUE CHECK ==========")

print("Invalid Geography:",
      (~df["Geography"].isin(
          ["France", "Spain", "Germany"]
      )).sum())

print("Invalid Gender:",
      (~df["Gender"].isin(
          ["Male", "Female"]
      )).sum())

for col in binary_columns:
    print(
        f"Invalid {col}:",
        (~df[col].isin([0, 1])).sum()
    )

# 9. Create a working copy
clean_df = df.copy()

# Remove non-analytical surname
clean_df = df.drop(columns=["Surname"])

# 10. Validate customer IDs before cleaning
assert clean_df["CustomerId"].notna().all()
assert clean_df["CustomerId"].is_unique

# 11. Save cleaned dataset
OUTPUT_FILE = OUTPUT_DIR / "European_Bank_Cleaned.csv"

clean_df.to_csv(OUTPUT_FILE, index=False)

print("\n========== CLEANING SUMMARY ==========")

print("Original Shape:", df.shape)
print("Cleaned Shape:", clean_df.shape)

print("Remaining Missing Values:",
      clean_df.isnull().sum().sum())

print("Remaining Duplicate Rows:",
      clean_df.duplicated().sum())

print("\nCleaned Dataset Saved Successfully!")
print("Location:", OUTPUT_FILE)
