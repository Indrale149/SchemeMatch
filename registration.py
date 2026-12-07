
import sqlite3
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_DIR / "database" / "schemematch.db"


def validate_beneficiary(data):
    if not data["beneficiary_id"].strip():
        raise ValueError("Beneficiary ID cannot be empty.")

    if data["age"] <= 0:
        raise ValueError("Age must be greater than zero.")

    if data["annual_income"] < 0:
        raise ValueError("Annual income cannot be negative.")

    if data["experience_years"] < 0:
        raise ValueError("Experience cannot be negative.")

    if data["funding_required"] < 0:
        raise ValueError("Funding requirement cannot be negative.")

    required_fields = [
        "state",
        "business_type",
        "business_size",
        "location_type"
    ]

    for field in required_fields:
        if not str(data[field]).strip():
            raise ValueError(f"{field} cannot be empty.")


def register_beneficiary(data):
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run python database/db.py first."
        )

    validate_beneficiary(data)

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute(
            """
            INSERT INTO beneficiaries (
                beneficiary_id,
                age,
                annual_income,
                state,
                business_type,
                experience_years,
                business_size,
                funding_required,
                location_type
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["beneficiary_id"].strip(),
                data["age"],
                data["annual_income"],
                data["state"].strip(),
                data["business_type"].strip(),
                data["experience_years"],
                data["business_size"].strip(),
                data["funding_required"],
                data["location_type"].strip()
            )
        )

        connection.commit()
        print("\nBeneficiary registered successfully!")
        print("Beneficiary ID:", data["beneficiary_id"])

    except sqlite3.IntegrityError:
        print("\nRegistration failed!")
        print("This Beneficiary ID already exists.")

    finally:
        connection.close()


def get_user_input():
    print("\n========== Beneficiary Registration ==========")

    data = {
        "beneficiary_id": input("Enter Beneficiary ID: "),
        "age": int(input("Enter Age: ")),
        "annual_income": float(input("Enter Annual Income: ")),
        "state": input("Enter State: "),
        "business_type": input("Enter Business Type: "),
        "experience_years": float(input("Enter Experience Years: ")),
        "business_size": input("Enter Business Size: "),
        "funding_required": float(input("Enter Funding Required: ")),
        "location_type": input("Enter Location Type (Rural/Urban): ")
    }

    return data


if __name__ == "__main__":
    try:
        beneficiary_data = get_user_input()
        register_beneficiary(beneficiary_data)

    except ValueError as error:
        print("\nInvalid input:", error)
