"""Upgrade the database without deleting anything. Safe to run many times."""
from backup_db import backup_database
from config import DB_PATH
from database.db import connect

NEW_COLUMNS = {
    "submission_id": "TEXT",
    "created_at": "TEXT",
    "status": "TEXT NOT NULL DEFAULT 'Pending'",
    "consent_at": "TEXT",
    "consent_version": "TEXT",
    "rubric_version": "TEXT",
}

NEW_TABLES = {
    "photos": """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        applicant_id INTEGER NOT NULL REFERENCES applicants(id),
        position INTEGER NOT NULL,
        path TEXT NOT NULL,
        story TEXT,
        exif_json TEXT,
        missing_fields TEXT,
        created_at TEXT
    """,
    "users": """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('admin', 'reviewer')),
        created_at TEXT
    """,
    "ai_evaluations": """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        applicant_id INTEGER NOT NULL REFERENCES applicants(id),
        rubric_version TEXT,
        photography_interest INTEGER,
        creativity INTEGER,
        technique INTEGER,
        motivation INTEGER,
        teamwork INTEGER,
        total_score INTEGER,
        recommendation TEXT,
        reasons_json TEXT,
        strengths_json TEXT,
        improvements_json TEXT,
        observations_json TEXT,
        questions_json TEXT,
        model TEXT,
        prompt_version TEXT,
        input_tokens INTEGER,
        output_tokens INTEGER,
        status TEXT NOT NULL,
        error TEXT,
        created_at TEXT
    """,
    "human_reviews": """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        applicant_id INTEGER NOT NULL REFERENCES applicants(id),
        reviewer_id INTEGER NOT NULL REFERENCES users(id),
        creativity INTEGER NOT NULL,
        technique INTEGER NOT NULL,
        motivation INTEGER NOT NULL,
        teamwork INTEGER NOT NULL,
        comment TEXT,
        created_at TEXT,
        UNIQUE (applicant_id, reviewer_id)
    """,
}


def names(conn, sql):
    return {row["name"] for row in conn.execute(sql)}


def migrate():
    existed = DB_PATH.exists()
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS applicants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT, experience TEXT, camera TEXT, skills TEXT,
                motivation TEXT, teamwork TEXT, total_score INTEGER,
                recommendation TEXT
            )
        """)
        columns = names(conn, "PRAGMA table_info(applicants)")
        tables = names(conn, "SELECT name FROM sqlite_master WHERE type='table'")

    missing_columns = [c for c in NEW_COLUMNS if c not in columns]
    missing_tables = [t for t in NEW_TABLES if t not in tables]
    if not missing_columns and not missing_tables:
        return

    if existed:
        backup_database()

    with connect() as conn:
        for column in missing_columns:
            conn.execute(
                f"ALTER TABLE applicants ADD COLUMN {column} {NEW_COLUMNS[column]}")
        for table in missing_tables:
            conn.execute(f"CREATE TABLE {table} ({NEW_TABLES[table]})")
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_submission "
            "ON applicants (submission_id)")
        conn.execute(
            "UPDATE applicants SET rubric_version = 'v1' "
            "WHERE rubric_version IS NULL")


if __name__ == "__main__":
    migrate()
    print("Database is up to date.")
