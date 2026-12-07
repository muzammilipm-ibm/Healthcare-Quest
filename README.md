# Healthcare Quest 🏥

A gamified healthcare learning platform that converts existing training material into interactive assessments. Built in a weekend to demonstrate product thinking, Python automation skills, and learning analytics — not just quiz trivia.

---

## What It Does

Healthcare training is typically a static PowerPoint deck that people click through once and forget. Healthcare Quest turns the same material into an engaging loop:

- Read a question drawn from real training content
- Select an answer — instant feedback with a full explanation
- Earn XP for correct answers
- Level up, unlock badges, and appear on the leaderboard
- Review your performance module-by-module on an analytics dashboard

---

## Demo Flow (5 minutes)

| Step | What to show                                                         |
| ---- | -------------------------------------------------------------------- |
| 1    | Landing page — enter a name, no password needed                     |
| 2    | Module selection — 5 topics, each with a live progress bar          |
| 3    | Quiz — click an answer, see instant feedback + explanation          |
| 4    | XP flash on correct answer, badge popup when thresholds hit          |
| 5    | Dashboard — bar chart (accuracy per module) + donut chart (overall) |
| 6    | Leaderboard — ranked table, your row highlighted                    |

---

## Features

### Learning Modules

Five modules sourced directly from `HealthcareDomainTraining.pptx`:

| Module                 | Topics covered                                                        |
| ---------------------- | --------------------------------------------------------------------- |
| Healthcare Foundations | Insurance basics, risk-sharing, key terms (EOB, COB, PHI)             |
| Managed Care Plans     | HMO, PPO, POS, Indemnity, Medicare, Medicaid, Tricare                 |
| Claims & Cost Sharing  | Deductible, coinsurance, copay, capitation, clearinghouses            |
| HIPAA & Compliance     | HIPAA titles, COBRA, Stark's Law, ERISA                               |
| Quality & Operations   | Credentialing, disease management, utilization management, NCQA/HEDIS |

### Gamification

- **+10 XP** per correct answer
- **5 levels** (Beginner → Healthcare Master) based on cumulative XP
- **8 badges**: Bronze (5 correct), Silver (20), Gold (40), plus one completion badge per module

### Retry Mode

- After finishing a module, a **Retry N Missed** button (module-complete page and module card) re-serves only questions never answered correctly (`/quiz/{module_id}?retry=1`)
- Retry continues until every missed question is answered correctly, then returns to the module-complete page
- XP is awarded only for the **first** correct answer to a question — retries can't be used to farm XP
- Correct-answer counts (badges, progress) use distinct questions, so a retry can earn a module badge
- Dashboard progress shows distinct questions; accuracy % still counts every attempt, including retries

### Sound Effects

- Synthesized in-browser via the Web Audio API (`static/sfx.js`) — no audio files, works offline
- **Click** on option select, **chime** on correct, **buzz** on wrong, **arpeggio** on badge earned, **fanfare** on module complete
- Badge sound takes priority over the correct-answer chime on the result page
- Navbar mute toggle (speaker icon); preference persisted in `localStorage` (`hq_muted`)
- AudioContext is created lazily inside a user gesture to satisfy browser autoplay policy

### Analytics Dashboard

- XP progress bar toward next level
- **Bar chart** — accuracy % per module (Chart.js)
- **Doughnut chart** — overall correct vs incorrect split (Chart.js)
- Module breakdown table with status (Not Started / In Progress / Done)
- Badge collection display

### Leaderboard

- All users ranked by XP
- Medal icons for top 3
- Your own row highlighted

---

## Tech Stack

| Layer     | Technology                      | Why                                              |
| --------- | ------------------------------- | ------------------------------------------------ |
| Backend   | Python + FastAPI                | Familiar, fast to build, automatic docs          |
| Database  | SQLite (stdlib `sqlite3`)     | Zero-dependency, single file, localhost-friendly |
| Templates | Jinja2                          | Server-rendered HTML, no frontend build step     |
| Styling   | Bootstrap 5.3 + Bootstrap Icons | Responsive out of the box                        |
| Charts    | Chart.js 4.4                    | Two chart types, CDN, no npm required            |
| Session   | HTTP cookie (8-hour)            | Simple name-based identity, no passwords         |
| Audio     | Web Audio API (vanilla JS)      | Synthesized SFX, no asset files or libraries     |

No React. No cloud. No Docker. Runs entirely on localhost inside VDAAS.

---

## Project Structure

```
Healthcare-Quest/
├── app/
│   ├── main.py           # FastAPI app, mounts static files, registers routes
│   ├── database.py       # SQLite schema creation + question seeder
│   ├── gamification.py   # XP → level formula, badge trigger logic
│   └── routes/
│       ├── quiz.py       # Landing, start, modules, quiz, submit, result, logout
│       ├── dashboard.py  # Personal analytics page
│       └── leaderboard.py
│   └── templates/
│       ├── base.html          # Shared navbar, Bootstrap, CSS variables
│       ├── index.html         # Landing / name entry
│       ├── modules.html       # Module selection with progress bars
│       ├── quiz.html          # One question at a time
│       ├── result.html        # Correct/wrong feedback + explanation
│       ├── module_complete.html
│       ├── dashboard.html     # Chart.js analytics
│       └── leaderboard.html
├── data/
│   ├── questions.json         # 30 questions, 5 modules (source of truth)
│   └── healthcare_quest.db    # SQLite DB (auto-created on first run)
├── static/
│   └── sfx.js                 # Web Audio sound effects + mute state
├── docs/
│   ├── HealthcareDomainTraining.pptx
│   ├── ANSWERKEY.md           # Answers + explanations for all 30 questions
│   └── MVP_plan.md            # Original weekend build plan
├── requirements.txt
└── README.md
```

---

## Database Schema

```
users           id, username, xp, level, streak, created_at
questions       id, module, module_id, question, options (JSON), answer, difficulty, explanation
quiz_attempts   id, user_id, question_id, module_id, selected, is_correct, xp_earned, attempted_at
badges          id, user_id, badge_name, badge_type, earned_at
```

Questions are seeded automatically from `data/questions.json` on first startup. The DB file is created in `data/` — delete it to reset all progress.

---

## Getting Started

### Prerequisites

- Python 3.10+
- All dependencies are pure Python — no system packages needed

### Install

```bash
pip install -r requirements.txt
```

### Run

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Then open **http://localhost:8000** in your browser.

The `--reload` flag restarts the server automatically when you edit any `.py` file. Remove it in a demo setting to avoid accidental restarts.

### Reset all data

```bash
del data\healthcare_quest.db
```

The database will be recreated with all 30 questions on the next server start.

---

## Question Bank

`data/questions.json` is the single source of truth for all quiz content. Each question follows this schema:

```json
{
  "id": 1,
  "module": "Healthcare Foundations",
  "module_id": "foundations",
  "question": "What is the basic principle on which insurance works?",
  "options": ["Profit maximization", "Risk-sharing across a large group", "..."],
  "answer": 1,
  "difficulty": "Easy",
  "explanation": "Insurance works on the principle of risk-sharing..."
}
```

- `answer` is the **0-based index** into the `options` array
- `difficulty` is `"Easy"`, `"Medium"`, or `"Hard"` — displayed as a badge on the quiz screen
- All 30 questions were written from the source PPT — no fabricated content

To add questions: edit `questions.json`, delete the `.db` file, restart the server.

---

## Architecture

```
HealthcareDomainTraining.pptx
        │
        ▼
  questions.json  (content layer — human-curated)
        │
        ▼
   FastAPI app
        │
   ┌────┼─────────┐
   ▼    ▼         ▼
 Quiz   XP     Dashboard
Engine  System  Analytics
        │
        ▼
      SQLite
```

---

## XP & Level System

| Level | Title             | XP Required |
| ----- | ----------------- | ----------- |
| 1     | Beginner          | 0           |
| 2     | Learner           | 100         |
| 3     | Practitioner      | 250         |
| 4     | Specialist        | 500         |
| 5     | Healthcare Master | 800         |

| Badge        | Trigger                                        |
| ------------ | ---------------------------------------------- |
| Bronze       | 5 correct answers (any module)                 |
| Silver       | 20 correct answers                             |
| Gold         | 40 correct answers                             |
| Module badge | All 6 questions in a module answered correctly |

---

## Known Limitations

- **Gold badge is unreachable.** Correct answers count once per distinct question, so the maximum is 30 — below the 40 required for Gold. Retry mode does not change this. Fix by adding ≥10 questions or lowering the threshold to 30.
- **Sound needs a prior interaction.** The module-complete fanfare relies on the user having already clicked on the page (browser autoplay policy); this holds in normal flow.

---

## Future Enhancements

- **AI-generated questions** — feed the PPT into an LLM to auto-generate and validate new questions
- **Personalized learning path** — serve questions in difficulty order based on individual accuracy
- **Team competitions** — group leaderboards for onboarding cohorts
- **Training effectiveness analytics** — manager view showing team-level accuracy trends over time

---

## Business Context

> *"The platform can be used to onboard new team members and reinforce mandatory healthcare/compliance training through measurable engagement and learning analytics."*

Traditional compliance training has no feedback loop — you can't tell if people understood the material. Healthcare Quest adds measurable outcomes (accuracy per topic, time-to-completion, badge attainment) that a manager or L&D team can act on.
