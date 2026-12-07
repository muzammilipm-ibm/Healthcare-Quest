"""
routes/quiz.py
--------------
Handles:
  GET  /               -> landing page (enter name)
  POST /start          -> create/lookup user, store in cookie, redirect to modules
  GET  /modules        -> module selection screen
  GET  /quiz/{module_id} -> serve questions for a module one at a time
                            (?retry=1 re-serves only questions never answered correctly)
  POST /submit         -> score an answer, award XP, check badges
  GET  /result         -> show answer feedback (correct/wrong + explanation)
"""

import json
import random
from fastapi import APIRouter, Request, Form, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from app.database import get_connection
from app import gamification

router = APIRouter()

BASE_DIR = Path(__file__).parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# XP per correct answer
XP_PER_CORRECT = 10

# Module metadata for display
MODULES = [
    {"id": "foundations",   "name": "Healthcare Foundations",  "icon": "bi-heart-pulse", "color": "primary"},
    {"id": "managed_care",  "name": "Managed Care Plans",      "icon": "bi-diagram-3",   "color": "success"},
    {"id": "claims",        "name": "Claims & Cost Sharing",   "icon": "bi-receipt",     "color": "warning"},
    {"id": "hipaa",         "name": "HIPAA & Compliance",      "icon": "bi-shield-lock", "color": "danger"},
    {"id": "quality",       "name": "Quality & Operations",    "icon": "bi-graph-up",    "color": "info"},
]


def _get_user_id(request: Request) -> int | None:
    uid = request.cookies.get("user_id")
    return int(uid) if uid else None


def _get_user(user_id: int) -> dict | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# Questions the user has attempted in a module but never answered correctly.
MISSED_SQL = """
    SELECT * FROM questions
    WHERE module_id = :m
      AND id IN (SELECT question_id FROM quiz_attempts WHERE user_id = :u AND module_id = :m)
      AND id NOT IN (SELECT question_id FROM quiz_attempts
                     WHERE user_id = :u AND module_id = :m AND is_correct = 1)
"""


def _missed_count(conn, user_id: int, module_id: str) -> int:
    return conn.execute(
        f"SELECT COUNT(*) FROM ({MISSED_SQL})", {"u": user_id, "m": module_id}
    ).fetchone()[0]


# ── Landing page ──────────────────────────────────────────────────────────────

@router.get("/", response_class=HTMLResponse)
def landing(request: Request):
    user_id = _get_user_id(request)
    if user_id:
        user = _get_user(user_id)
        if user:
            return RedirectResponse("/modules")
    return templates.TemplateResponse("index.html", {"request": request})


@router.post("/start")
def start(request: Request, response: Response, username: str = Form(...)):
    username = username.strip()
    if not username:
        return RedirectResponse("/", status_code=302)

    conn = get_connection()
    # Look up or create the user
    row = conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
    if row:
        user_id = row["id"]
    else:
        cur = conn.execute("INSERT INTO users (username) VALUES (?)", (username,))
        user_id = cur.lastrowid
        conn.commit()
    conn.close()

    resp = RedirectResponse("/modules", status_code=302)
    resp.set_cookie("user_id", str(user_id), max_age=60 * 60 * 8)  # 8-hour session
    return resp


# ── Module selection ──────────────────────────────────────────────────────────

@router.get("/modules", response_class=HTMLResponse)
def modules_page(request: Request):
    user_id = _get_user_id(request)
    if not user_id:
        return RedirectResponse("/")
    user = _get_user(user_id)

    # Count how many questions each module has and how many the user has attempted
    conn = get_connection()
    module_progress = {}
    for m in MODULES:
        total = conn.execute(
            "SELECT COUNT(*) FROM questions WHERE module_id = ?", (m["id"],)
        ).fetchone()[0]
        attempted = conn.execute(
            "SELECT COUNT(DISTINCT question_id) FROM quiz_attempts WHERE user_id = ? AND module_id = ?",
            (user_id, m["id"])
        ).fetchone()[0]
        correct = conn.execute(
            "SELECT COUNT(DISTINCT question_id) FROM quiz_attempts WHERE user_id = ? AND module_id = ? AND is_correct = 1",
            (user_id, m["id"])
        ).fetchone()[0]
        module_progress[m["id"]] = {
            "total": total, "attempted": attempted, "correct": correct,
            "missed": _missed_count(conn, user_id, m["id"]),
        }
    conn.close()

    return templates.TemplateResponse("modules.html", {
        "request": request,
        "user": user,
        "modules": MODULES,
        "module_progress": module_progress,
    })


# ── Quiz (one question at a time) ─────────────────────────────────────────────

@router.get("/quiz/{module_id}", response_class=HTMLResponse)
def quiz(request: Request, module_id: str, retry: int = 0):
    user_id = _get_user_id(request)
    if not user_id:
        return RedirectResponse("/")

    module = next((m for m in MODULES if m["id"] == module_id), None)
    if not module:
        return RedirectResponse("/modules")

    conn = get_connection()
    params = {"u": user_id, "m": module_id}
    if retry:
        # Retry mode: only questions attempted but never answered correctly
        sql = MISSED_SQL
    else:
        # Normal mode: questions the user hasn't answered yet in this module
        sql = """
            SELECT * FROM questions
            WHERE module_id = :m
              AND id NOT IN (SELECT question_id FROM quiz_attempts WHERE user_id = :u AND module_id = :m)
        """
    question_row = conn.execute(f"{sql} ORDER BY RANDOM() LIMIT 1", params).fetchone()
    conn.close()

    if not question_row:
        # Module complete
        return RedirectResponse(f"/module_complete/{module_id}")

    question = dict(question_row)
    question["options"] = json.loads(question["options"])

    user = _get_user(user_id)
    return templates.TemplateResponse("quiz.html", {
        "request": request,
        "user": user,
        "module": module,
        "question": question,
        "retry": retry,
    })


# ── Submit answer ─────────────────────────────────────────────────────────────

@router.post("/submit")
def submit(
    request: Request,
    question_id: int = Form(...),
    module_id: str = Form(...),
    selected: int = Form(...),
    retry: int = Form(0),
):
    user_id = _get_user_id(request)
    if not user_id:
        return RedirectResponse("/")

    conn = get_connection()
    q = conn.execute("SELECT * FROM questions WHERE id = ?", (question_id,)).fetchone()
    is_correct = 1 if selected == q["answer"] else 0
    # XP only for the first correct answer to a question (prevents farming via retry/resubmit)
    already_correct = conn.execute(
        "SELECT 1 FROM quiz_attempts WHERE user_id = ? AND question_id = ? AND is_correct = 1",
        (user_id, question_id)
    ).fetchone()
    xp_earned = XP_PER_CORRECT if is_correct and not already_correct else 0

    # Record the attempt
    conn.execute("""
        INSERT INTO quiz_attempts (user_id, question_id, module_id, selected, is_correct, xp_earned)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, question_id, module_id, selected, is_correct, xp_earned))

    # Update user XP and recalculate level
    conn.execute("UPDATE users SET xp = xp + ? WHERE id = ?", (xp_earned, user_id))
    user_row = conn.execute("SELECT xp FROM users WHERE id = ?", (user_id,)).fetchone()
    new_level = gamification.xp_to_level(user_row["xp"])
    conn.execute("UPDATE users SET level = ? WHERE id = ?", (new_level, user_id))

    # Check and award badges
    total_correct = conn.execute(
        "SELECT COUNT(DISTINCT question_id) FROM quiz_attempts WHERE user_id = ? AND is_correct = 1", (user_id,)
    ).fetchone()[0]
    new_badges = gamification.check_badges(conn, user_id, total_correct, module_id)

    conn.commit()
    conn.close()

    # Build result URL to pass context via query params (simple, no session needed)
    from urllib.parse import urlencode
    params = urlencode({
        "question_id": question_id,
        "module_id": module_id,
        "selected": selected,
        "is_correct": is_correct,
        "xp_earned": xp_earned,
        "new_badges": ",".join(new_badges) if new_badges else "",
        "retry": retry,
    })
    return RedirectResponse(f"/result?{params}", status_code=302)


# ── Result / Feedback page ────────────────────────────────────────────────────

@router.get("/result", response_class=HTMLResponse)
def result(
    request: Request,
    question_id: int,
    module_id: str,
    selected: int,
    is_correct: int,
    xp_earned: int,
    new_badges: str = "",
    retry: int = 0,
):
    user_id = _get_user_id(request)
    if not user_id:
        return RedirectResponse("/")

    conn = get_connection()
    q = dict(conn.execute("SELECT * FROM questions WHERE id = ?", (question_id,)).fetchone())
    conn.close()
    q["options"] = json.loads(q["options"])

    module = next((m for m in MODULES if m["id"] == module_id), None)
    user = _get_user(user_id)
    badges_earned = [b for b in new_badges.split(",") if b]

    return templates.TemplateResponse("result.html", {
        "request": request,
        "user": user,
        "module": module,
        "question": q,
        "selected": selected,
        "is_correct": bool(is_correct),
        "xp_earned": xp_earned,
        "badges_earned": badges_earned,
        "retry": retry,
    })


# ── Module complete ────────────────────────────────────────────────────────────

@router.get("/module_complete/{module_id}", response_class=HTMLResponse)
def module_complete(request: Request, module_id: str):
    user_id = _get_user_id(request)
    if not user_id:
        return RedirectResponse("/")
    module = next((m for m in MODULES if m["id"] == module_id), None)
    user = _get_user(user_id)

    conn = get_connection()
    correct = conn.execute(
        "SELECT COUNT(DISTINCT question_id) FROM quiz_attempts WHERE user_id=? AND module_id=? AND is_correct=1",
        (user_id, module_id)
    ).fetchone()[0]
    total = conn.execute(
        "SELECT COUNT(*) FROM questions WHERE module_id=?", (module_id,)
    ).fetchone()[0]
    missed = _missed_count(conn, user_id, module_id)
    conn.close()

    return templates.TemplateResponse("module_complete.html", {
        "request": request,
        "user": user,
        "module": module,
        "correct": correct,
        "total": total,
        "missed": missed,
    })


# ── Logout ────────────────────────────────────────────────────────────────────

@router.get("/logout")
def logout():
    resp = RedirectResponse("/", status_code=302)
    resp.delete_cookie("user_id")
    return resp
