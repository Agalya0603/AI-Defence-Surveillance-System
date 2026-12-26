import json
from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from auth.auth_routes import get_current_user
from database.database_manager import get_connection


router = APIRouter(
    prefix="/api/offline",
    tags=["Offline Synchronization"]
)


class OfflineEventRequest(BaseModel):
    event_id: str = Field(min_length=36, max_length=36)
    event_data: dict
    created_at: str = Field(min_length=1, max_length=64)


@router.post("/sync")
def sync_offline_event(
    request: OfflineEventRequest,
    current_user=Depends(get_current_user)
):
    try:
        UUID(request.event_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid event ID"
        )

    event_json = json.dumps(
        request.event_data,
        ensure_ascii=False
    )

    if len(event_json.encode("utf-8")) > 32768:
        raise HTTPException(
            status_code=413,
            detail="Event data exceeds the 32 KB limit"
        )

    try:
        datetime.fromisoformat(
            request.created_at.replace("Z", "+00:00")
        )
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid event timestamp"
        )

    user_id = int(current_user["sub"])
    received_at = datetime.now(timezone.utc).isoformat()

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO offline_events
            (event_id, user_id, event_data, created_at,
             received_at, sync_status)
            VALUES (?, ?, ?, ?, ?, 'SYNCED')
            """,
            (
                request.event_id,
                user_id,
                event_json,
                request.created_at,
                received_at
            )
        )

        if cursor.rowcount == 0:
            existing = connection.execute(
                """
                SELECT user_id
                FROM offline_events
                WHERE event_id = ?
                """,
                (request.event_id,)
            ).fetchone()

            if existing is None or existing["user_id"] != user_id:
                raise HTTPException(
                    status_code=409,
                    detail="Event ID conflict"
                )

            connection.commit()

            return {
                "message": "Event was already synchronized",
                "event_id": request.event_id,
                "sync_status": "ALREADY_SYNCED"
            }

        connection.execute(
            """
            INSERT INTO audit_logs
            (action, module_name, details, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                "OFFLINE_EVENT_SYNCED",
                "OFFLINE_SYNC",
                json.dumps({
                    "event_id": request.event_id,
                    "username": current_user["username"]
                }),
                received_at
            )
        )

        connection.commit()

        return {
            "message": "Offline event synchronized successfully",
            "event_id": request.event_id,
            "sync_status": "SYNCED"
        }

    except HTTPException:
        connection.rollback()
        raise
    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Offline synchronization failed"
        )
    finally:
        connection.close()
