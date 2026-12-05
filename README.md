# CareerNova AI — Intelligent Career Intelligence Platform

Predictive AI for workforce intelligence and autonomous job applications.

Final year BS (Computer Science) project — Government Post Graduate College, Landikota, Khyber, affiliated with the University of Peshawar (Session 2022–2026).
Submitted by **Muhammad Hayat (222811)**.

---

## What it is

CareerNova AI is a full-stack, AI-powered career intelligence platform that combines six modules into a single intelligent platform for a job search:

| # | Module | What it does |
|---|--------|--------------|
| 1 | **Predictive Hiring Analytics** | Weekly hiring trend and a short forecast for a role, built from **real job postings** that the app records in its database from live job boards (Remotive, RemoteOK, Arbeitnow). When there is not enough real data yet, it says so instead of drawing a chart. |
| 2 | **Global Salary Mapping** | Interactive world map of median salary, remote share, demand and growth for any role. US figures use official data, 17 more countries use a 2025 developer survey, and the rest are estimates marked with a confidence level. Trend chart: last 12 months and next 10 years. |
| 3 | **AI Career Copilot** | A 90-day learning roadmap from curated, field-specific plans (40 fields covering all 65 roles: real courses, tools, projects and certifications), personalised to your skills, plus **real open vacancies** for the role. GPT-4o is used instead if a key is configured. |
| 4 | **Skill Gap Analyzer** | Parses an uploaded resume (PDF/DOCX/TXT), extracts skills (taxonomy matching with aliases and guards) and compares them with a job description (skill coverage + TF-IDF similarity). |
| 5 | **AI Job Risk Assessment** | A RandomForest classifier plus similarity search (trained on 110 jobs) estimates a role's AI-automation exposure (Low/Medium/High) with drivers, resilience tips, and a confidence level that says how much to trust the answer. |
| 6 | **Autonomous Job Application Agent** | Matches a resume against real, currently open vacancies, ranks them by fit, and drafts a tailored cover letter + resume bullet suggestions per job. |

The app shows **real data or says there is none**: built-in sample data (sample jobs, simulated hiring history) is switched off by default (`DEMO_DATA_ENABLED=false`) and exists only for offline demos and automated tests. Every AI-style feature that needs an external key (GPT-4o, Adzuna) still works without it. How good the models are, measured honestly, is in **[EVALUATION.md](EVALUATION.md)**.

---

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, Tailwind CSS, React Router, Recharts, react-simple-maps |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Auth | JWT (python-jose) + bcrypt password hashing |
| Database | SQLite (default) — swappable to Postgres via `DATABASE_URL` |
| ML / Data | scikit-learn (LinearRegression, RandomForestClassifier, TF-IDF), pandas, numpy |
| Resume parsing | pdfplumber, python-docx |
| Optional AI | OpenAI API (GPT-4o) |
| Optional live jobs | Adzuna Jobs API |
| Testing | pytest + httpx (backend tests for every module) |
| Deployment | Docker + docker-compose (nginx-served frontend, proxied API) |

---

## Project structure

```
project/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app + router wiring + global error handlers
│   │   ├── config.py            # Settings (env-driven, safe defaults)
│   │   ├── database.py          # SQLAlchemy session/engine
│   │   ├── security.py          # JWT + password hashing
│   │   ├── models/
│   │   │   ├── db_models.py     # ORM tables (User, ResumeProfile, SavedRoadmap, ApplicationLog)
│   │   │   └── schemas.py       # Pydantic request/response schemas
│   │   ├── routers/             # One router per module (auth, hiring, salary, copilot, skillgap, risk, autoapply, dashboard)
│   │   ├── services/            # Business logic + ML for each module
│   │   └── utils/taxonomy.py    # Skills taxonomy + course catalog
│   ├── tests/                   # pytest suite — one file per module, isolated in-memory DB
│   ├── requirements.txt
│   ├── run.py                   # `python run.py` — dev server with auto-reload
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/               # One page per module + Landing/Login/Register
│   │   ├── components/
│   │   │   ├── layout/          # Sidebar (desktop + mobile drawer), Topbar, AppLayout
│   │   │   └── ui/              # Reusable UI primitives (Button, Card, Badge, GaugeChart, ErrorBoundary, ...)
│   │   ├── context/              # AuthContext, ResumeContext, ToastContext
│   │   ├── hooks/                # useDocumentTitle, useDebounce, useLocalStorage, useMediaQuery
│   │   ├── api/client.js         # Axios instance with auth interceptor
│   │   └── utils/                # Client-side export helpers (roadmap/cover-letter download)
│   ├── public/                   # favicon, manifest, robots.txt
│   ├── Dockerfile
│   ├── nginx.conf
│   └── .env.example
├── docker-compose.yml
└── README.md
```

---

## Getting started (local, without Docker)

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm

### 1. Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env        # Windows
# cp .env.example .env        # macOS / Linux

python run.py
```

The API starts at **http://127.0.0.1:8000** (interactive docs at `/docs`, health check at `/api/health`). The SQLite database (`careernova.db`) and its tables are created automatically on first run.

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

The app starts at **http://localhost:5173** and proxies `/api/*` requests to the backend automatically (see `vite.config.js`).

### 3. Open the app

Visit `http://localhost:5173`. You can explore every module immediately in demo mode — create a free account to save your resume, roadmaps, and application queue across sessions.

---

## Getting started (Docker)

With Docker Desktop installed:

```bash
docker compose up --build
```

- Frontend (nginx, proxies `/api` to the backend container): **http://localhost**
- Backend API: **http://localhost:8000**

SQLite data persists in a named volume (`careernova-data`) across container restarts. To enable GPT-4o or live job listings, uncomment and fill in the relevant environment variables in `docker-compose.yml` before running.

---

## Running the tests and the model evaluation

```bash
cd backend
pip install -r requirements.txt   # includes pytest + httpx
pytest
python evaluate_models.py          # measures the models and writes evaluation_report.md
```

The suite spins up an isolated in-memory SQLite database per run (never touches `careernova.db`) and covers registration/login, every module's core endpoint, deterministic-output guarantees, and authorization checks (e.g. the application queue requires a logged-in user).

---

## Optional: unlock live AI and live job data

CareerNova AI works completely out of the box. Add either of these to `backend/.env` to upgrade specific features:

```env
# Richer Career Copilot roadmaps + cover letters (GPT-4o instead of the built-in template engine)
OPENAI_API_KEY=sk-...

# Optional extra job coverage in Auto-Apply and Copilot (Adzuna), on top of the free boards
# that need no key (Remotive, RemoteOK, Arbeitnow)
ADZUNA_APP_ID=...
ADZUNA_APP_KEY=...

# Developer/demo only: bring back the built-in SAMPLE jobs and SIMULATED hiring history.
# Leave this off to see only real data.
# DEMO_DATA_ENABLED=true
```

Get a free Adzuna developer key at https://developer.adzuna.com.

---

## Design notes

- **Every "AI" feature degrades gracefully.** If no `OPENAI_API_KEY` is set, the Career Copilot and cover-letter generator fall back to a deterministic, still-personalized template engine — the app never shows a broken or empty state for lack of a key.
- **Auto-Apply never automates actual submissions.** It matches, ranks, and drafts — the person reviews and clicks through to apply manually. This is a deliberate choice: automated login/submission against LinkedIn/Indeed/Glassdoor violates their terms of service.
- **Real data or an honest "no data".** Job vacancies come from live job boards and every one links to its real posting; when none exist for a role, the app says so and links to job-board searches. Hiring trends are counted from real postings recorded in the database, and no chart is drawn until there is enough history. Where a number is an estimate (for example salary for countries without survey data), it is labelled with a confidence level.
- **Measured, not claimed.** Model accuracy is measured with leave-one-out validation and a held-out test set (`backend/evaluate_models.py`, results in `EVALUATION.md`), including the weak spots.
- **The frontend never crashes to a blank screen.** A top-level error boundary catches render errors and shows a recovery screen instead, and a toast notification system surfaces every API error inline without blocking the rest of the page.
- **Mobile-first navigation.** The sidebar collapses into a slide-out drawer under the `md` breakpoint, and every page/table is usable down to phone widths.

---

## Roadmap / future work

Carried over from the project proposal's future-work section:

- AI mock interview simulator with voice input and feedback
- Company-side recruiter dashboard
- Native mobile app (iOS/Android)
- Blockchain-verified certificate integration
- True PDF export for the generated roadmap and cover letters (currently exports as a clean `.txt` file — no extra dependencies required to run the project)
- Frontend test suite (Vitest + React Testing Library) to complement the existing backend pytest coverage

---

## License

Academic project — Government Post Graduate College, Landikota, Khyber, affiliated with University of Peshawar. Not licensed for commercial redistribution.
