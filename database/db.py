"""All SQLite operations."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime

from config import DB_PATH, MODEL, PROMPT_VERSION, RUBRIC_VERSION


@contextmanager
def connect():
    """Open the database, save on success, and always close it."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:          # commits, or rolls back if there is an error
            yield conn
    finally:
        conn.close()


def now():
    return datetime.now().isoformat(sep=" ", timespec="seconds")


def save_application(submission_id, name, experience, camera, skills,
                     motivation, teamwork):
    """Save the form first. The same submission ID is never saved twice."""
    with connect() as conn:
        conn.execute("""
            INSERT OR IGNORE INTO applicants
            (submission_id, created_at, rubric_version, name, experience,
             camera, skills, motivation, teamwork)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (submission_id, now(), RUBRIC_VERSION, name, experience,
              camera, skills, motivation, teamwork))
        row = conn.execute(
            "SELECT id FROM applicants WHERE submission_id = ?",
            (submission_id,)
        ).fetchone()
        return row["id"]


def is_evaluated(applicant_id):
    with connect() as conn:
        return conn.execute(
            "SELECT 1 FROM ai_evaluations "
            "WHERE applicant_id = ? AND status = 'complete'",
            (applicant_id,)
        ).fetchone() is not None


def save_evaluation(applicant_id, evaluation, total_score):
    """Save the whole AI result, not only the total."""
    with connect() as conn:
        conn.execute("""
            INSERT INTO ai_evaluations
            (applicant_id, rubric_version, photography_interest, creativity,
             motivation, teamwork, total_score, recommendation,
             strengths_json, improvements_json, model, prompt_version,
             status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'complete', ?)
        """, (applicant_id, RUBRIC_VERSION, evaluation.photography_interest,
              evaluation.creativity, evaluation.motivation,
              evaluation.teamwork, total_score, evaluation.recommendation,
              json.dumps(evaluation.strengths),
              json.dumps(evaluation.improvements),
              MODEL, PROMPT_VERSION, now()))
        conn.execute(
            "UPDATE applicants SET total_score = ?, recommendation = ? "
            "WHERE id = ?",
            (total_score, evaluation.recommendation, applicant_id))


def save_failed_evaluation(applicant_id, error):
    with connect() as conn:
        conn.execute("""
            INSERT INTO ai_evaluations
            (applicant_id, rubric_version, model, prompt_version,
             status, error, created_at)
            VALUES (?, ?, ?, ?, 'failed', ?, ?)
        """, (applicant_id, RUBRIC_VERSION, MODEL, PROMPT_VERSION,
              error, now()))


def list_applicants():
    with connect() as conn:
        rows = conn.execute("""
            SELECT a.id, a.name, a.created_at, a.status, a.total_score,
                   a.recommendation,
                   (SELECT status FROM ai_evaluations e
                    WHERE e.applicant_id = a.id
                    ORDER BY e.id DESC LIMIT 1) AS ai_status
            FROM applicants a ORDER BY a.id DESC
        """).fetchall()
        return [dict(row) for row in rows]


def get_applicant(applicant_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM applicants WHERE id = ?",
                           (applicant_id,)).fetchone()
        return dict(row) if row else None


def get_latest_evaluation(applicant_id):
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM ai_evaluations WHERE applicant_id = ? "
            "ORDER BY id DESC LIMIT 1", (applicant_id,)).fetchone()
        return dict(row) if row else None


def add_user(username, password_hash, role):
    with connect() as conn:
        conn.execute(
            "INSERT INTO users (username, password_hash, role, created_at) "
            "VALUES (?, ?, ?, ?)", (username, password_hash, role, now()))


def get_user(username):
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE username = ?",
                           (username,)).fetchone()
        return dict(row) if row else None
