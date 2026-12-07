"""
routes/dashboard.py
-------------------
GET /dashboard -> personal analytics dashboard

Data returned to the template:
  - user stats (xp, level, streak)
  - per-module accuracy (for the bar chart)
  - overall accuracy (for the donut chart)
  - badge list
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from app.database import get_connection
from app.routes.quiz import MODULES, _get_user_id, _get_user

router = APIRouter()

BASE_DIR = Path(__file__).parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    user_id = _get_user_id(request)
    if not user_id:
        return RedirectResponse("/")

    user = _get_user(user_id)
    conn = get_connection()

    # ── Per-module stats (feeds the bar chart) ─────────────────────────────
    # We need: module name, questions attempted, questions correct
    module_stats = []
    for m in MODULES:
        # attempted/correct = distinct questions (progress); attempts/correct_attempts include retries (accuracy)
        attempted, attempts = conn.execute(
            "SELECT COUNT(DISTINCT question_id), COUNT(*) FROM quiz_attempts WHERE user_id=? AND module_id=?",
            (user_id, m["id"])
        ).fetchone()
        correct, correct_attempts = conn.execute(
            "SELECT COUNT(DISTINCT question_id), COUNT(*) FROM quiz_attempts WHERE user_id=? AND module_id=? AND is_correct=1",
            (user_id, m["id"])
        ).fetchone()
        total_q = conn.execute(
            "SELECT COUNT(*) FROM questions WHERE module_id=?", (m["id"],)
        ).fetchone()[0]
        accuracy = round((correct_attempts / attempts * 100), 1) if attempts > 0 else 0
        module_stats.append({
            "name": m["name"],
            "id": m["id"],
            "color": m["color"],
            "attempted": attempted,
            "correct": correct,
            "total": total_q,
            "accuracy": accuracy,
            "completed": attempted >= total_q and total_q > 0,
        })

    # ── Overall stats (feeds the donut chart) ─────────────────────────────
    total_attempted = conn.execute(
        "SELECT COUNT(*) FROM quiz_attempts WHERE user_id=?", (user_id,)
    ).fetchone()[0]
    total_correct = conn.execute(
        "SELECT COUNT(*) FROM quiz_attempts WHERE user_id=? AND is_correct=1", (user_id,)
    ).fetchone()[0]
    overall_accuracy = round((total_correct / total_attempted * 100), 1) if total_attempted > 0 else 0

    # ── Badges ───────────────────────────────────────────────────────────
    badge_rows = conn.execute(
        "SELECT badge_name, badge_type, earned_at FROM badges WHERE user_id=? ORDER BY earned_at",
        (user_id,)
    ).fetchall()
    badges = [dict(r) for r in badge_rows]

    conn.close()

    # Compute XP needed for next level
    from app.gamification import LEVEL_THRESHOLDS
    current_level = user["level"]
    next_level_xp = LEVEL_THRESHOLDS.get(current_level + 1, None)
    xp_progress_pct = 0
    if next_level_xp:
        prev_xp = LEVEL_THRESHOLDS.get(current_level, 0)
        xp_progress_pct = int((user["xp"] - prev_xp) / (next_level_xp - prev_xp) * 100)
        xp_progress_pct = min(xp_progress_pct, 100)

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "module_stats": module_stats,
        "total_attempted": total_attempted,
        "total_correct": total_correct,
        "overall_accuracy": overall_accuracy,
        "badges": badges,
        "next_level_xp": next_level_xp,
        "xp_progress_pct": xp_progress_pct,
    })
