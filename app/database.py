"""
database.py
-----------
Sets up the SQLite database using Python's built-in sqlite3 module.
We keep this dependency-free on purpose: no SQLAlchemy, no ORM.
This keeps the code readable and avoids version conflicts inside VDAAS.

Tables:
  users        - one row per learner session
  questions    - loaded once from data/questions.json
  quiz_attempts - every answer a user submits
  badges       - earned badges per user
"""

import sqlite3
import json
import os
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "healthcare_quest.db"
QUESTIONS_PATH = Path(__file__).parent.parent / "data" / "questions.json"


def get_connection() -> sqlite3.Connection:
    """Return a connection with row_factory so rows behave like dicts."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create all tables and seed questions on first run."""
    conn = get_connection()
    cur = conn.cursor()

    # --- users ---
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            username  TEXT    UNIQUE NOT NULL,
            xp        INTEGER DEFAULT 0,
            level     INTEGER DEFAULT 1,
            streak    INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # --- questions ---
    cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id          INTEGER PRIMARY KEY,
            module      TEXT NOT NULL,
            module_id   TEXT NOT NULL,
            question    TEXT NOT NULL,
            options     TEXT NOT NULL,   -- JSON array stored as text
            answer      INTEGER NOT NULL, -- index into options
            difficulty  TEXT NOT NULL,
            explanation TEXT NOT NULL
        )
    """)

    # --- quiz_attempts ---
    cur.execute("""
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id      INTEGER NOT NULL,
            question_id  INTEGER NOT NULL,
            module_id    TEXT    NOT NULL,
            selected     INTEGER NOT NULL,  -- index chosen by user
            is_correct   INTEGER NOT NULL,  -- 0 or 1
            xp_earned    INTEGER DEFAULT 0,
            attempted_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id)     REFERENCES users(id),
            FOREIGN KEY (question_id) REFERENCES questions(id)
        )
    """)

    # --- badges ---
    cur.execute("""
        CREATE TABLE IF NOT EXISTS badges (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            badge_name TEXT    NOT NULL,
            badge_type TEXT    NOT NULL,  -- bronze / silver / gold / module
            earned_at  TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()

    # Seed questions from JSON only if the table is empty
    count = cur.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    if count == 0:
        with open(QUESTIONS_PATH, encoding="utf-8") as f:
            questions = json.load(f)
        for q in questions:
            cur.execute("""
                INSERT INTO questions (id, module, module_id, question, options, answer, difficulty, explanation)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                q["id"],
                q["module"],
                q["module_id"],
                q["question"],
                json.dumps(q["options"]),
                q["answer"],
                q["difficulty"],
                q["explanation"]
            ))
        conn.commit()

    conn.close()
