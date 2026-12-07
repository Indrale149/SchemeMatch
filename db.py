
import sqlite3
import pandas as pd
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]

DATABASE_PATH = PROJECT_DIR / "database" / "schemematch.db"
BENEFICIARY_CSV = PROJECT_DIR / "data" / "beneficiaries.csv"
SCHEME_CSV = PROJECT_DIR / "data" / "schemes.csv"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS beneficiaries (
                beneficiary_id TEXT PRIMARY KEY,
                age INTEGER,
                annual_income REAL,
                state TEXT,
                business_type TEXT,
                experience_years REAL,
                business_size TEXT,
                funding_required REAL,
                location_type TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS schemes (
                scheme_id TEXT PRIMARY KEY,
                scheme_name TEXT,
                description TEXT,
                min_age INTEGER,
                max_age INTEGER,
                max_annual_income REAL,
                eligible_business_types TEXT,
                eligible_location_types TEXT,
                min_experience_years REAL,
                max_funding_amount REAL
            )
        """)

    print("Database tables created successfully!")


def import_beneficiaries():
    if not BENEFICIARY_CSV.exists():
        raise FileNotFoundError("beneficiaries.csv not found.")

    df = pd.read_csv(BENEFICIARY_CSV)

    columns = [
        "beneficiary_id", "age", "annual_income", "state",
        "business_type", "experience_years", "business_size",
        "funding_required", "location_type"
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO beneficiaries VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(beneficiary_id) DO UPDATE SET
                age = excluded.age,
                annual_income = excluded.annual_income,
                state = excluded.state,
                business_type = excluded.business_type,
                experience_years = excluded.experience_years,
                business_size = excluded.business_size,
                funding_required = excluded.funding_required,
                location_type = excluded.location_type
            """,
            [
                tuple(row)
                for row in df[columns].itertuples(index=False, name=None)
            ]
        )

    print("Beneficiary data imported successfully!")


def import_schemes():
    if not SCHEME_CSV.exists():
        raise FileNotFoundError("schemes.csv not found.")

    df = pd.read_csv(SCHEME_CSV)

    columns = [
        "scheme_id", "scheme_name", "description", "min_age",
        "max_age", "max_annual_income", "eligible_business_types",
        "eligible_location_types", "min_experience_years",
        "max_funding_amount"
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO schemes VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(scheme_id) DO UPDATE SET
                scheme_name = excluded.scheme_name,
                description = excluded.description,
                min_age = excluded.min_age,
                max_age = excluded.max_age,
                max_annual_income = excluded.max_annual_income,
                eligible_business_types = excluded.eligible_business_types,
                eligible_location_types = excluded.eligible_location_types,
                min_experience_years = excluded.min_experience_years,
                max_funding_amount = excluded.max_funding_amount
            """,
            [
                tuple(row)
                for row in df[columns].itertuples(index=False, name=None)
            ]
        )

    print("Scheme data imported successfully!")


def show_database_records():
    with get_connection() as connection:

        beneficiaries = connection.execute(
            "SELECT * FROM beneficiaries"
        ).fetchall()

        schemes = connection.execute(
            "SELECT * FROM schemes"
        ).fetchall()

    print("\nTotal beneficiaries:", len(beneficiaries))
    print("Total schemes:", len(schemes))


def initialize_database():
    create_tables()
    import_beneficiaries()
    import_schemes()
    show_database_records()


if __name__ == "__main__":
    initialize_database()
