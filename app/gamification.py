"""
gamification.py
---------------
Centralises all XP / level / badge logic.

Level thresholds (cumulative XP needed to REACH that level):
  Level 1 = 0 XP    (starting level)
  Level 2 = 100 XP
  Level 3 = 250 XP
  Level 4 = 500 XP
  Level 5 = 800 XP  (master)

Badge triggers (based on total correct answers across all modules):
  Bronze  = 5  correct answers
  Silver  = 20 correct answers
  Gold    = 40 correct answers

Correct answers are counted per distinct question, so retrying a missed
question can complete a module but cannot inflate the totals.

Module-completion badges (awarded when all 6 questions in a module are correct):
  "HIPAA Expert"       - hipaa module complete
  "Claims Champion"    - claims module complete
  "Care Navigator"     - managed_care module complete
  "Quality Guardian"   - quality module complete
  "Foundation Scholar" - foundations module complete
"""

import sqlite3

# Maps level number -> minimum XP to reach that level
LEVEL_THRESHOLDS: dict[int, int] = {
    1: 0,
    2: 100,
    3: 250,
    4: 500,
    5: 800,
}

LEVEL_TITLES: dict[int, str] = {
    1: "Beginner",
    2: "Learner",
    3: "Practitioner",
    4: "Specialist",
    5: "Healthcare Master",
}


def xp_to_level(xp: int) -> int:
    """Given total XP, return the current level (1–5)."""
    level = 1
    for lvl, threshold in sorted(LEVEL_THRESHOLDS.items()):
        if xp >= threshold:
            level = lvl
    return level


# Badge triggers: (badge_name, badge_type, required_correct_answers)
STREAK_BADGES = [
    ("Bronze Badge", "bronze", 5),
    ("Silver Badge", "silver", 20),
    ("Gold Badge",   "gold",   40),
]

MODULE_BADGES = {
    "hipaa":        ("HIPAA Expert",       "module"),
    "claims":       ("Claims Champion",    "module"),
    "managed_care": ("Care Navigator",     "module"),
    "quality":      ("Quality Guardian",   "module"),
    "foundations":  ("Foundation Scholar", "module"),
}

MODULE_TOTAL_QUESTIONS = 6  # each module has 6 questions in our question bank


def _already_has_badge(conn: sqlite3.Connection, user_id: int, badge_name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM badges WHERE user_id=? AND badge_name=?", (user_id, badge_name)
    ).fetchone()
    return row is not None


def check_badges(
    conn: sqlite3.Connection,
    user_id: int,
    total_correct: int,
    module_id: str,
) -> list[str]:
    """
    Check if any new badges should be awarded.
    Awards them in-DB and returns a list of newly awarded badge names.
    Call this inside the same transaction as the quiz_attempt insert.
    """
    new_badges: list[str] = []

    # ── XP / streak badges ──────────────────────────────────────────────────
    for badge_name, badge_type, threshold in STREAK_BADGES:
        if total_correct >= threshold and not _already_has_badge(conn, user_id, badge_name):
            conn.execute(
                "INSERT INTO badges (user_id, badge_name, badge_type) VALUES (?, ?, ?)",
                (user_id, badge_name, badge_type)
            )
            new_badges.append(badge_name)

    # ── Module-completion badge ─────────────────────────────────────────────
    module_correct = conn.execute(
        "SELECT COUNT(DISTINCT question_id) FROM quiz_attempts WHERE user_id=? AND module_id=? AND is_correct=1",
        (user_id, module_id)
    ).fetchone()[0]

    if module_id in MODULE_BADGES and module_correct >= MODULE_TOTAL_QUESTIONS:
        badge_name, badge_type = MODULE_BADGES[module_id]
        if not _already_has_badge(conn, user_id, badge_name):
            conn.execute(
                "INSERT INTO badges (user_id, badge_name, badge_type) VALUES (?, ?, ?)",
                (user_id, badge_name, badge_type)
            )
            new_badges.append(badge_name)

    return new_badges
