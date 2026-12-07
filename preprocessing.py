
import pandas as pd
import numpy as np

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline


# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_DIR / "data" / "beneficiaries.csv"


# Columns used for machine learning
NUMERICAL_FEATURES = [
    "age",
    "annual_income",
    "experience_years",
    "funding_required"
]

CATEGORICAL_FEATURES = [
    "state",
    "business_type",
    "business_size",
    "location_type"
]


# Load beneficiary dataset
def load_beneficiaries():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    if df.empty:
        raise ValueError("Beneficiary dataset is empty.")

    print("Dataset loaded successfully!")
    print("Total beneficiaries:", len(df))

    return df


# Clean beneficiary dataset
def clean_data(df):

    df = df.copy()

    required_columns = (
        NUMERICAL_FEATURES
        + CATEGORICAL_FEATURES
        + ["beneficiary_id"]
    )

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # Remove duplicate beneficiaries
    df = df.drop_duplicates(
        subset=["beneficiary_id"]
    )

    # Convert numerical columns
    for col in NUMERICAL_FEATURES:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    # Clean categorical columns
    for col in CATEGORICAL_FEATURES:
        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    print("Data cleaning completed!")

    return df


# Prepare data for machine learning
def prepare_features(df):

    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(
            handle_unknown="ignore",
            sparse_output=False
        ))
    ])

    preprocessor = ColumnTransformer([
        ("numerical", numerical_pipeline,
         NUMERICAL_FEATURES),

        ("categorical", categorical_pipeline,
         CATEGORICAL_FEATURES)
    ])

    X = preprocessor.fit_transform(df)

    print("Feature preprocessing completed!")
    print("Processed data shape:", X.shape)

    return X, preprocessor


# Main preprocessing function
def process_data():

    df = load_beneficiaries()

    df = clean_data(df)

    X, preprocessor = prepare_features(df)

    return df, X, preprocessor


# Run directly for testing
if __name__ == "__main__":

    df, X, preprocessor = process_data()

    print("\nProcessed Dataset:")
    print(df.head())

    print("\nMachine Learning Features:")
    print(X)
