"""
routes/leaderboard.py
---------------------
GET /leaderboard -> shows all users ranked by XP
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from app.database import get_connection
from app.routes.quiz import _get_user_id, _get_user

router = APIRouter()

BASE_DIR = Path(__file__).parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@router.get("/leaderboard", response_class=HTMLResponse)
def leaderboard(request: Request):
    user_id = _get_user_id(request)
    if not user_id:
        return RedirectResponse("/")

    user = _get_user(user_id)
    conn = get_connection()

    rows = conn.execute("""
        SELECT
            u.id,
            u.username,
            u.xp,
            u.level,
            COUNT(DISTINCT qa.question_id) AS attempted,
            SUM(CASE WHEN qa.is_correct = 1 THEN 1 ELSE 0 END) AS correct
        FROM users u
        LEFT JOIN quiz_attempts qa ON qa.user_id = u.id
        GROUP BY u.id
        ORDER BY u.xp DESC
        LIMIT 20
    """).fetchall()

    conn.close()

    board = []
    for rank, row in enumerate(rows, start=1):
        r = dict(row)
        r["rank"] = rank
        r["accuracy"] = round(r["correct"] / r["attempted"] * 100, 1) if r["attempted"] else 0
        r["is_me"] = r["id"] == user_id
        board.append(r)

    return templates.TemplateResponse("leaderboard.html", {
        "request": request,
        "user": user,
        "board": board,
    })
