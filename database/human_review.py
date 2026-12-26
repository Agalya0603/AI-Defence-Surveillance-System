from datetime import datetime, timezone

from database.database_manager import get_connection


def ensure_review_schema(connection):
    columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(human_reviews)"
        ).fetchall()
    ]

    if "anomaly_event_id" not in columns:
        connection.execute("""
            ALTER TABLE human_reviews
            ADD COLUMN anomaly_event_id INTEGER
            REFERENCES anomaly_events(id)
        """)


def get_pending_reviews():

    connection = get_connection()

    try:
        ensure_review_schema(connection)

        records = connection.execute("""
            SELECT *
            FROM anomaly_events
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in records]

    finally:
        connection.close()


def get_review_history():

    connection = get_connection()

    try:
        ensure_review_schema(connection)

        records = connection.execute("""
            SELECT
                h.id,
                h.anomaly_event_id,
                a.entity_id,
                h.review_status,
                h.reviewer_name,
                h.review_comments,
                h.reviewed_at
            FROM human_reviews h
            LEFT JOIN anomaly_events a
                ON h.anomaly_event_id = a.id
            ORDER BY h.id DESC
        """).fetchall()

        return [dict(row) for row in records]

    finally:
        connection.close()


def submit_human_review(
    anomaly_event_id,
    reviewer_name,
    review_status,
    review_comments
):

    allowed_statuses = ["APPROVED", "REJECTED"]

    if review_status not in allowed_statuses:
        raise ValueError("Status must be APPROVED or REJECTED.")

    if not reviewer_name or not reviewer_name.strip():
        raise ValueError("Reviewer name is required.")

    connection = get_connection()

    try:
        ensure_review_schema(connection)

        event = connection.execute("""
            SELECT id
            FROM anomaly_events
            WHERE id = ?
        """, (anomaly_event_id,)).fetchone()

        if event is None:
            raise ValueError("Anomaly record not found.")

        now = datetime.now(timezone.utc).isoformat()

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO human_reviews
            (
                anomaly_event_id,
                review_status,
                reviewer_name,
                review_comments,
                reviewed_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            anomaly_event_id,
            review_status,
            reviewer_name.strip(),
            (review_comments or "").strip(),
            now
        ))

        review_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO audit_logs
            (action, module_name, details, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            review_status,
            "HUMAN_REVIEW",
            f"Review ID {review_id} for anomaly event "
            f"{anomaly_event_id}, submitted by {reviewer_name.strip()}",
            now
        ))

        connection.commit()

        return review_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":

    print("\nHUMAN REVIEW MODULE")
    print("=" * 40)

    records = get_pending_reviews()

    for record in records:
        print(
            "ID:", record["id"],
            "| Entity:", record["entity_id"],
            "| Status:", record["analysis_status"],
            "| Score:", record["anomaly_score"]
        )

    print("\nReview functions are ready.")
