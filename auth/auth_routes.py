import json
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from auth.user_manager import authenticate_user
from auth.token_manager import create_access_token, verify_access_token
from database.database_manager import get_connection


router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=72)


def record_admin_login_audit(action, username):
    connection = get_connection()

    try:
        details = {
            "username": username,
            "login_status": action
        }

        connection.execute(
            """
            INSERT INTO audit_logs
            (action, module_name, details, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                action,
                "ADMIN_AUTHENTICATION",
                json.dumps(details),
                datetime.now(timezone.utc).isoformat()
            )
        )

        connection.commit()

    finally:
        connection.close()


def record_reviewer_login_audit(action, username):
    connection = get_connection()

    try:
        details = {
            "username": username,
            "login_status": action
        }

        connection.execute(
            """
            INSERT INTO audit_logs
            (action, module_name, details, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                action,
                "REVIEWER_AUTHENTICATION",
                json.dumps(details),
                datetime.now(timezone.utc).isoformat()
            )
        )

        connection.commit()

    finally:
        connection.close()


@router.post("/login")
def login(request: LoginRequest):
    user = authenticate_user(
        request.username,
        request.password
    )

    if not user:
        connection = get_connection()

        try:
            account = connection.execute(
                """
                SELECT role
                FROM users
                WHERE username = ?
                """,
                (request.username.strip(),)
            ).fetchone()
        finally:
            connection.close()

        if account and account["role"] == "ADMIN":
            record_admin_login_audit(
                "ADMIN_LOGIN_FAILED",
                request.username.strip()
            )
        elif account and account["role"] == "REVIEWER":
            record_reviewer_login_audit(
                "REVIEWER_LOGIN_FAILED",
                request.username.strip()
            )

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if user["role"] == "ADMIN":
        record_admin_login_audit(
            "ADMIN_LOGIN_SUCCESS",
            user["username"]
        )
    elif user["role"] == "REVIEWER":
        record_reviewer_login_audit(
            "REVIEWER_LOGIN_SUCCESS",
            user["username"]
        )

    token = create_access_token(user)

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "username": user["username"],
            "role": user["role"]
        }
    }


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    payload = verify_access_token(credentials.credentials)

    if not payload:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        user_id = int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid access token"
        )

    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT id, username, email, role, is_active
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()
    finally:
        connection.close()

    if user is None or user["is_active"] != 1:
        raise HTTPException(
            status_code=401,
            detail="User account is inactive or unavailable"
        )

    return {
        "sub": str(user["id"]),
        "username": user["username"],
        "email": user["email"],
        "role": user["role"]
    }


def require_roles(*allowed_roles):
    def role_checker(current_user=Depends(get_current_user)):
        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )

        return current_user

    return role_checker


@router.get("/me")
def get_me(current_user=Depends(get_current_user)):
    return {
        "user_id": current_user["sub"],
        "username": current_user["username"],
        "role": current_user["role"]
    }
