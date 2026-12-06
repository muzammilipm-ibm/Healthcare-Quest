"""
main.py
-------
FastAPI application entry point.

Run with:
    uvicorn app.main:app --reload --port 8000

Then open: http://localhost:8000
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.database import init_db
from app.routes import quiz, dashboard, leaderboard

# Create the FastAPI app
app = FastAPI(title="Healthcare Quest", version="1.0.0")

# Serve static files (CSS, JS if any)
BASE_DIR = Path(__file__).parent.parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Register route modules
app.include_router(quiz.router)
app.include_router(dashboard.router)
app.include_router(leaderboard.router)


@app.on_event("startup")
def startup():
    """Initialise the database on first run."""
    init_db()
