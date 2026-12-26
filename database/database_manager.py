import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_FILE = PROJECT_ROOT / "database" / "defence_surveillance.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():

    print("\nSQLITE DATABASE INITIALIZATION")
    print("=" * 45)

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS data_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_name TEXT NOT NULL,
            data_type TEXT NOT NULL,
            record_data TEXT NOT NULL,
            reliability_score REAL,
            collection_time TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS anomaly_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entity_id TEXT NOT NULL,
            analysis_status TEXT NOT NULL,
            anomaly_score REAL,
            analysis_type TEXT,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ai_explanations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_name TEXT,
            explanation TEXT NOT NULL,
            explanation_status TEXT NOT NULL,
            generated_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS human_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            review_status TEXT NOT NULL,
            reviewer_name TEXT,
            review_comments TEXT,
            reviewed_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            module_name TEXT NOT NULL,
            details TEXT,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('ADMIN', 'REVIEWER')),
            is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
            created_at TEXT NOT NULL,
            last_login_at TEXT
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS offline_events (
            event_id TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            event_data TEXT NOT NULL,
            created_at TEXT NOT NULL,
            received_at TEXT NOT NULL,
            sync_status TEXT NOT NULL DEFAULT 'SYNCED',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    connection.commit()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """)

    tables = cursor.fetchall()

    print("\nDatabase created successfully.")

    print("\nDATABASE TABLES")
    print("-" * 30)

    for table in tables:
        print("Created:", table["name"])

    connection.close()

    print("\nDatabase location:", DATABASE_FILE)

    return DATABASE_FILE


if __name__ == "__main__":
    initialize_database()
