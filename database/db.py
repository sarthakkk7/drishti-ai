"""All SQLite operations."""
import sqlite3

from config import DB_PATH


def create_database():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applicants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            experience TEXT,
            camera TEXT,
            skills TEXT,
            motivation TEXT,
            teamwork TEXT,
            total_score INTEGER,
            recommendation TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_applicant(
    name, experience, camera, skills,
    motivation, teamwork, total_score, recommendation
):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO applicants
        (name, experience, camera, skills, motivation,
         teamwork, total_score, recommendation)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        experience,
        camera,
        skills,
        motivation,
        teamwork,
        total_score,
        recommendation
    ))

    conn.commit()
    conn.close()
