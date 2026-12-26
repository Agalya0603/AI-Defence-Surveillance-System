from datetime import datetime, timezone

from database.database_manager import get_connection
from auth.password_manager import hash_password, verify_password


VALID_ROLES = {"ADMIN", "REVIEWER"}


def create_user(username, email, password, role="REVIEWER"):
    username = username.strip()
    email = email.strip().lower()
    role = role.strip().upper()

    if not username or not email:
        raise ValueError("Username and email are required.")

    if role not in VALID_ROLES:
        raise ValueError("Invalid user role.")

    password_hash = hash_password(password)
    created_at = datetime.now(timezone.utc).isoformat()

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO users (
                username, email, password_hash,
                role, is_active, created_at
            )
            VALUES (?, ?, ?, ?, 1, ?)
        """, (username, email, password_hash, role, created_at))

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def authenticate_user(username, password):
    connection = get_connection()

    try:
        user = connection.execute("""
            SELECT id, username, email, password_hash, role, is_active
            FROM users
            WHERE username = ?
        """, (username.strip(),)).fetchone()

        if user is None or user["is_active"] != 1:
            return None

        if not verify_password(password, user["password_hash"]):
            return None

        login_time = datetime.now(timezone.utc).isoformat()

        connection.execute("""
            UPDATE users
            SET last_login_at = ?
            WHERE id = ?
        """, (login_time, user["id"]))

        connection.commit()

        return {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "role": user["role"]
        }

    finally:
        connection.close()


def get_user_by_username(username):
    connection = get_connection()

    try:
        user = connection.execute("""
            SELECT id, username, email, role, is_active, created_at
            FROM users
            WHERE username = ?
        """, (username.strip(),)).fetchone()

        return dict(user) if user else None

    finally:
        connection.close()
