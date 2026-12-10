import pandas as pd
import json
import os

def load_config(path="config.json"):
    with open(path) as f:
        return json.load(f)

def clean_data(df, config):
    # Step 1 - Clean text FIRST, so duplicates match
    for col in config["text_columns"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.title()
    # Step 2 - Now remove duplicates
    df = df.drop_duplicates()
    # Step 3 - Handle missing values
    for col, method in config["missing_values"].items():
        if col in df.columns:
            if method == "median":
                df[col] = df[col].fillna(df[col].median())
            elif method == "mode":
                df[col] = df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else "Unknown")
            elif method == "unknown":
                df[col] = df[col].fillna("Unknown")
    for col, dtype in config["type_conversions"].items():
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    if 'age' in df.columns:
        df = df[(df['age'] >= 0) & (df['age'] <= 120)]
    return df

def transform_data(df):
    def get_age_group(age):
        if age < 25: return "Young"
        elif age < 40: return "Adult"
        else: return "Senior"
    df['age_group'] = df['age'].apply(get_age_group)
    def get_salary_cat(sal):
        if sal < 40000: return "Low"
        elif sal < 70000: return "Medium"
        else: return "High"
    df['salary_category'] = df['salary'].apply(get_salary_cat)
    df['joining_date'] = pd.to_datetime(df['joining_date'], errors='coerce')
    df['joining_year'] = df['joining_date'].dt.year
    return df

def main():
    config = load_config()
    df = pd.read_csv("data/input.csv")
    print(f"Original rows: {len(df)}")
    transformed = transform_data(clean_data(df, config))
    os.makedirs("data", exist_ok=True)
    transformed.to_csv("data/output.csv", index=False)
    print(f"Cleaned rows: {len(transformed)}")
    print(transformed.head())

if __name__ == "__main__":
    main()