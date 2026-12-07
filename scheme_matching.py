import sqlite3
from pathlib import Path
import pandas as pd
from database.user_profile_db import get_profile

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_DIR / "database" / "schemematch.db"


def get_connection():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError("Database not found. Run python database/db.py first.")
    return sqlite3.connect(DATABASE_PATH)


def load_data():
    connection = get_connection()
    try:
        beneficiaries = pd.read_sql_query("SELECT * FROM beneficiaries", connection)
        schemes = pd.read_sql_query("SELECT * FROM schemes", connection)
    finally:
        connection.close()
    if beneficiaries.empty:
        raise ValueError("No beneficiaries found in database.")
    if schemes.empty:
        raise ValueError("No schemes found in database.")
    return beneficiaries, schemes


def load_schemes():
    connection = get_connection()
    try:
        schemes = pd.read_sql_query("SELECT * FROM schemes", connection)
    finally:
        connection.close()
    if schemes.empty:
        raise ValueError("No schemes found in database.")
    return schemes


def _missing(value):
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _number(value):
    if _missing(value) or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _split_values(value):
    if _missing(value) or not str(value).strip():
        return []
    return [part.strip().casefold() for part in str(value).split("|") if part.strip()]


def check_profile_eligibility(profile, scheme):
    passed, failed, pending = [], [], []

    age = _number(profile.get("age"))
    min_age, max_age = _number(scheme.get("min_age")), _number(scheme.get("max_age"))
    if min_age is not None or max_age is not None:
        if age is None:
            pending.append("Age information is missing")
        elif min_age is not None and age < min_age:
            failed.append(f"Age is below the minimum of {min_age:g}")
        elif max_age is not None and age > max_age:
            failed.append(f"Age is above the maximum of {max_age:g}")
        else:
            passed.append("Age is within the scheme's stated range")

    max_income = _number(scheme.get("max_annual_income"))
    income = _number(profile.get("annual_family_income"))
    if max_income is not None:
        # The profile form defines 0 as unknown, not as zero income.
        if income is None or income == 0:
            pending.append("Annual family income is missing or marked unknown")
        elif income > max_income:
            failed.append(f"Annual family income exceeds ₹{max_income:,.0f}")
        else:
            passed.append("Annual family income is within the stated limit")

    eligible_businesses = _split_values(scheme.get("eligible_business_types"))
    if eligible_businesses:
        owner = str(profile.get("business_owner", "")).strip().casefold()
        if owner == "no":
            failed.append("This scheme requires an eligible business")
        elif owner != "yes":
            pending.append("Business ownership needs verification")
        else:
            business_type = str(profile.get("business_type", "")).strip().casefold()
            if not business_type:
                pending.append("Business type has not been provided")
            elif business_type not in eligible_businesses:
                failed.append("Business type is not in the scheme's eligible list")
            else:
                passed.append("Business type is included in the eligible list")

    eligible_locations = _split_values(scheme.get("eligible_location_types"))
    if eligible_locations:
        location = str(profile.get("location_type", "")).strip().casefold()
        if not location:
            pending.append("Rural/urban location is missing")
        elif location not in eligible_locations:
            failed.append("Location type is not in the scheme's eligible list")
        else:
            passed.append("Location type meets the stated condition")

    min_experience = _number(scheme.get("min_experience_years"))
    if min_experience is not None and min_experience > 0:
        owner = str(profile.get("business_owner", "")).strip().casefold()
        if owner == "no":
            failed.append("The scheme requires business experience")
        elif owner != "yes":
            pending.append("Business experience needs verification")
        else:
            experience = _number(profile.get("experience_years"))
            if experience is None:
                pending.append("Business experience has not been provided")
            elif experience < min_experience:
                failed.append(f"Business experience is below {min_experience:g} years")
            else:
                passed.append("Business experience meets the minimum")

    if failed:
        status = "Not eligible"
    elif pending:
        status = "Needs verification"
    elif passed:
        status = "Potentially eligible"
    else:
        status = "Needs verification"
        pending.append("No supported eligibility conditions were available to evaluate")

    return {
        "status": status,
        "passed_conditions": passed,
        "failed_conditions": failed,
        "needs_verification": pending,
        "reason": "; ".join(passed + failed + pending)
    }


def match_user_profile(user_id):
    saved = get_profile(user_id)
    if saved is None:
        raise ValueError(f"User profile '{user_id}' was not found.")
    schemes = load_schemes()
    rows = []
    for _, scheme in schemes.iterrows():
        result = check_profile_eligibility(saved["profile"], scheme)
        rows.append({
            "scheme_id": scheme.get("scheme_id", ""),
            "scheme_name": scheme.get("scheme_name", "Unnamed scheme"),
            "description": scheme.get("description", ""),
            "status": result["status"],
            "max_funding_amount": scheme.get("max_funding_amount"),
            "passed_conditions": result["passed_conditions"],
            "failed_conditions": result["failed_conditions"],
            "needs_verification": result["needs_verification"],
            "reason": result["reason"],
            "application_url": scheme.get("application_url", ""),
            "source_url": scheme.get("source_url", "")
        })
    return pd.DataFrame(rows)


# Keep the original beneficiary-based workflow available for existing pages.
def check_eligibility(beneficiary, scheme):
    reasons = []
    if not scheme["min_age"] <= beneficiary["age"] <= scheme["max_age"]:
        reasons.append("Age does not meet the required range")
    if beneficiary["annual_income"] > scheme["max_annual_income"]:
        reasons.append("Annual income exceeds the allowed limit")
    if beneficiary["business_type"] not in str(scheme["eligible_business_types"]).split("|"):
        reasons.append("Business type is not eligible")
    if beneficiary["location_type"] not in str(scheme["eligible_location_types"]).split("|"):
        reasons.append("Location type is not eligible")
    if beneficiary["experience_years"] < scheme["min_experience_years"]:
        reasons.append("Business experience is below the minimum")
    if beneficiary["funding_required"] > scheme["max_funding_amount"]:
        reasons.append("Funding requirement exceeds the maximum amount")
    return len(reasons) == 0, reasons


def match_schemes(beneficiary_id):
    beneficiaries, schemes = load_data()
    row = beneficiaries[beneficiaries["beneficiary_id"] == beneficiary_id]
    if row.empty:
        raise ValueError(f"Beneficiary ID '{beneficiary_id}' was not found.")
    beneficiary = row.iloc[0]
    matches = []
    for _, scheme in schemes.iterrows():
        eligible, reasons = check_eligibility(beneficiary, scheme)
        matches.append({
            "scheme_id": scheme["scheme_id"],
            "scheme_name": scheme["scheme_name"],
            "potential_match": eligible,
            "max_funding_amount": scheme["max_funding_amount"],
            "reason": "All sample conditions passed" if eligible else "; ".join(reasons)
        })
    return pd.DataFrame(matches)


def display_matches(beneficiary_id):
    results = match_schemes(beneficiary_id)
    print("\nScheme Matching Results\n" + "=" * 50)
    print("Beneficiary ID:", beneficiary_id)
    print(results[["scheme_name", "potential_match", "reason"]].to_string(index=False))
    return results


if __name__ == "__main__":
    display_matches("B001")
