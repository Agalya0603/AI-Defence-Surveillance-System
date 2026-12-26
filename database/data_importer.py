import json
from pathlib import Path
from datetime import datetime, timezone

from database.database_manager import get_connection


ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    if not path.exists():
        print("File unavailable:", path.name)
        return None

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def integrate_database():

    print("\nPROJECT DATA TO SQLITE INTEGRATION")
    print("=" * 45)

    fused = read_json(ROOT / "data_fusion" / "fused_data.json")
    anomalies = read_json(ROOT / "anomaly_detection" / "anomaly_results.json")
    gemini = read_json(ROOT / "decision_intelligence" / "gemini_explanation.json")

    connection = get_connection()

    inserted = {
        "data_records": 0,
        "anomaly_events": 0,
        "ai_explanations": 0
    }

    skipped = {
        "data_records": 0,
        "anomaly_events": 0,
        "ai_explanations": 0
    }

    try:
        cursor = connection.cursor()
        now = datetime.now(timezone.utc).isoformat()

        # 1. Data source records
        if fused:
            sources = fused.get("data_sources", {})

            reliability = {
                item["source"]: item.get("reliability_score")
                for item in fused.get("reliability_reports", [])
            }

            for source_name, record in sources.items():

                if source_name == "nasa_satellite" and not record:
                    print("NASA FIRMS: No observations to insert.")
                    continue

                records = record if isinstance(record, list) else [record]

                reliability_key = source_name.replace("_", " ").title()

                for item in records:
                    record_json = json.dumps(
                        item,
                        sort_keys=True,
                        default=str
                    )

                    existing = cursor.execute("""
                        SELECT id FROM data_records
                        WHERE source_name = ?
                        AND record_data = ?
                        LIMIT 1
                    """, (source_name, record_json)).fetchone()

                    if existing:
                        skipped["data_records"] += 1
                        continue

                    cursor.execute("""
                        INSERT INTO data_records
                        (source_name, data_type, record_data,
                         reliability_score, collection_time)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        source_name,
                        item.get("data_type", "environmental_or_simulated"),
                        record_json,
                        reliability.get(reliability_key),
                        now
                    ))

                    inserted["data_records"] += 1

        # 2. Anomaly results
        if anomalies:
            for item in anomalies.get("results", []):

                existing = cursor.execute("""
                    SELECT id FROM anomaly_events
                    WHERE entity_id = ?
                    AND analysis_status = ?
                    AND anomaly_score IS ?
                    AND analysis_type IS ?
                    LIMIT 1
                """, (
                    item.get("entity_id"),
                    item.get("analysis_status"),
                    item.get("anomaly_score"),
                    item.get("analysis_type")
                )).fetchone()

                if existing:
                    skipped["anomaly_events"] += 1
                    continue

                cursor.execute("""
                    INSERT INTO anomaly_events
                    (entity_id, analysis_status, anomaly_score,
                     analysis_type, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    item.get("entity_id"),
                    item.get("analysis_status"),
                    item.get("anomaly_score"),
                    item.get("analysis_type"),
                    now
                ))

                inserted["anomaly_events"] += 1

        # 3. Gemini explanation
        if gemini and gemini.get("status") == "SUCCESS":

            existing = cursor.execute("""
                SELECT id FROM ai_explanations
                WHERE model_name IS ?
                AND explanation = ?
                AND explanation_status = ?
                LIMIT 1
            """, (
                gemini.get("model"),
                gemini.get("explanation"),
                gemini.get("status")
            )).fetchone()

            if existing:
                skipped["ai_explanations"] += 1
            else:
                cursor.execute("""
                    INSERT INTO ai_explanations
                    (model_name, explanation, explanation_status, generated_at)
                    VALUES (?, ?, ?, ?)
                """, (
                    gemini.get("model"),
                    gemini.get("explanation"),
                    gemini.get("status"),
                    gemini.get("generated_at", now)
                ))

                inserted["ai_explanations"] += 1

        # 4. Audit log only when new records were inserted
        total_inserted = sum(inserted.values())

        if total_inserted > 0:
            cursor.execute("""
                INSERT INTO audit_logs
                (action, module_name, details, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                "DATA_IMPORT",
                "DATABASE_INTEGRATION",
                f"Inserted {total_inserted} new project records. "
                f"Details: {inserted}",
                now
            ))

        connection.commit()

        print("\nDATABASE IMPORT SUMMARY")
        print("=" * 40)

        for table in inserted:
            print(
                f"{table}: "
                f"{inserted[table]} inserted, "
                f"{skipped[table]} skipped"
            )

        print("\nTOTAL NEW RECORDS:", total_inserted)

        print("\nDATABASE TOTALS")

        for table in [
            "data_records",
            "anomaly_events",
            "ai_explanations",
            "human_reviews",
            "audit_logs"
        ]:
            count = cursor.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count}")

        print("\nDatabase integration completed.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    integrate_database()
