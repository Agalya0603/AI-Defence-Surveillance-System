import json
import sqlite3

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from auth.auth_routes import require_roles
from auth.user_manager import create_user
from database.database_manager import get_connection


router = APIRouter(
    prefix="/admin",
    tags=["Admin User Management"]
)

admin_only = require_roles("ADMIN")


class AdminUserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=1, max_length=72)
    role: str = "REVIEWER"


def write_audit_log(connection, action, module_name, details):
    connection.execute(
        """
        INSERT INTO audit_logs
        (action, module_name, details, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (
            action,
            module_name,
            json.dumps(details),
            datetime.now(timezone.utc).isoformat()
        )
    )


@router.post("/users", status_code=201)
def admin_create_user(
    request: AdminUserCreate,
    current_user=Depends(admin_only)
):
    try:
        create_user(
            username=request.username,
            email=request.email,
            password=request.password,
            role=request.role
        )
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Username or email already exists"
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    connection = get_connection()

    try:
        created_user = connection.execute(
            "SELECT id FROM users WHERE username = ?",
            (request.username,)
        ).fetchone()

        if created_user is None:
            raise HTTPException(
                status_code=500,
                detail="Created user could not be found"
            )

        write_audit_log(
            connection,
            "USER_CREATED",
            "ADMIN_USER_MANAGEMENT",
            {
                "admin_username": current_user.get("username"),
                "user_id": created_user["id"],
                "username": request.username,
                "role": request.role.upper()
            }
        )

        connection.commit()

    finally:
        connection.close()

    return {
        "message": "User created successfully",
        "username": request.username,
        "role": request.role.upper()
    }


@router.get("/users")
def list_users(current_user=Depends(admin_only)):
    connection = get_connection()

    try:
        users = connection.execute(
            """
            SELECT id, username, email, role,
                   is_active, created_at, last_login_at
            FROM users
            ORDER BY id
            """
        ).fetchall()

        return {
            "total_users": len(users),
            "users": [dict(user) for user in users]
        }

    finally:
        connection.close()


@router.patch("/users/{user_id}/deactivate")
def deactivate_user(
    user_id: int,
    current_user=Depends(admin_only)
):
    if str(user_id) == current_user["sub"]:
        raise HTTPException(
            status_code=400,
            detail="Admin cannot deactivate their own account"
        )

    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT id, username, role, is_active
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        if user["is_active"] == 0:
            raise HTTPException(
                status_code=400,
                detail="User is already inactive"
            )

        connection.execute(
            "UPDATE users SET is_active = 0 WHERE id = ?",
            (user_id,)
        )

        write_audit_log(
            connection,
            "USER_DEACTIVATED",
            "ADMIN_USER_MANAGEMENT",
            {
                "admin_username": current_user.get("username"),
                "user_id": user_id,
                "username": user["username"],
                "role": user["role"]
            }
        )

        connection.commit()

        return {
            "message": "User deactivated successfully",
            "user_id": user_id
        }

    finally:
        connection.close()



@router.get("/audit-logs")
def get_admin_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    current_user=Depends(admin_only)
):
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT id, action, module_name, details, created_at
            FROM audit_logs
            ORDER BY created_at DESC, id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        audit_logs = []

        for row in rows:
            log = dict(row)

            try:
                log["details"] = json.loads(log["details"]) if log["details"] else {}
            except (json.JSONDecodeError, TypeError):
                pass

            audit_logs.append(log)

        return {
            "total_records": len(audit_logs),
            "limit": limit,
            "audit_logs": audit_logs
        }

    finally:
        connection.close()
