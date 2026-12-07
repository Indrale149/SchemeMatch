
import sqlite3
import json
import uuid
from pathlib import Path
from datetime import datetime


PROJECT_DIR = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_DIR / "database" / "schemematch.db"


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def create_profile_table():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                age INTEGER,
                state TEXT,
                district TEXT,
                location_type TEXT,
                profile_data TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        connection.commit()
        print("User profile table created successfully!")

    finally:
        connection.close()


def validate_profile(data):
    if not data.get("full_name", "").strip():
        raise ValueError("Full name is required.")

    age = data.get("age")

    if age not in (None, ""):
        try:
            age = int(age)
        except (ValueError, TypeError):
            raise ValueError("Age must be a valid number.")

        if age < 1 or age > 120:
            raise ValueError("Please enter a valid age.")

    income = data.get("annual_family_income")

    if income not in (None, ""):
        try:
            income = float(income)
        except (ValueError, TypeError):
            raise ValueError("Annual family income must be numeric.")

        if income < 0:
            raise ValueError("Income cannot be negative.")

    return True


def save_profile(data):
    validate_profile(data)

    user_id = str(uuid.uuid4())
    current_time = datetime.now().isoformat(timespec="seconds")

    profile_data = data.copy()
    profile_data["full_name"] = data["full_name"].strip()

    age = data.get("age")
    age = int(age) if age not in (None, "") else None

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO user_profiles (
                user_id,
                full_name,
                age,
                state,
                district,
                location_type,
                profile_data,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            profile_data["full_name"],
            age,
            data.get("state", ""),
            data.get("district", ""),
            data.get("location_type", ""),
            json.dumps(profile_data),
            current_time,
            current_time
        ))

        connection.commit()
        return user_id

    finally:
        connection.close()


def get_profile(user_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT user_id, profile_data, created_at, updated_at
            FROM user_profiles
            WHERE user_id = ?
        """, (user_id,))

        result = cursor.fetchone()

        if result is None:
            return None

        return {
            "user_id": result[0],
            "profile": json.loads(result[1]),
            "created_at": result[2],
            "updated_at": result[3]
        }

    finally:
        connection.close()


def list_profiles():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT user_id, full_name, age, state, district, created_at
            FROM user_profiles
            ORDER BY created_at DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def update_profile(user_id, data):
    validate_profile(data)

    current_time = datetime.now().isoformat(timespec="seconds")

    age = data.get("age")
    age = int(age) if age not in (None, "") else None

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE user_profiles
            SET full_name = ?,
                age = ?,
                state = ?,
                district = ?,
                location_type = ?,
                profile_data = ?,
                updated_at = ?
            WHERE user_id = ?
        """, (
            data["full_name"].strip(),
            age,
            data.get("state", ""),
            data.get("district", ""),
            data.get("location_type", ""),
            json.dumps(data),
            current_time,
            user_id
        ))

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()
