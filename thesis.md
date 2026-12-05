# CareerNova AI: An Intelligent Career Intelligence Platform

**Predictive AI for Workforce Intelligence and Autonomous Job Applications**

A thesis submitted in partial fulfilment of the requirements for the degree of
**Bachelor of Science in Computer Science (BS CS)**

| | |
|---|---|
| **Submitted by** | Muhammad Hayat |
| **Roll number** | 222811 |
| **Session** | 2022 to 2026 |
| **Supervisor** | [Supervisor name, designation] |
| **Department** | [Department of Computer Science] |
| **Institution** | Government Post Graduate College, Landikota, Khyber |
| **Affiliated with** | University of Peshawar |
| **Date** | November 2026 |

---

> **Notes for the author (delete this box before submission).**
> 1. Every technical statement in this thesis was written from the project's source code and its
>    own documents (`README.md`, `EVALUATION.md`, `AUDIT_REPORT.md`, `DEPLOYMENT.md`).
> 2. Items in `[square brackets]` are placeholders that only you can fill in: supervisor, department,
>    acknowledgements, committee names, and your university's required front-matter pages.
> 3. The evaluation numbers in Chapter 6 are copied from `EVALUATION.md` (produced by
>    `backend/evaluate_models.py`). Re-run `python evaluate_models.py` before submission and update
>    them if they differ.
> 4. Chapter 2 (literature review) cites a small set of well-known works. Extend it with the
>    sources your supervisor expects, and check each reference against your university's citation
>    style before submission.

---

## Declaration

I, Muhammad Hayat, declare that this thesis is my own work, that it has not been submitted before
for any degree, and that all sources I used are acknowledged in the text and the reference list.

Signature: ______________________  Date: ______________

## Certificate of Approval

This is to certify that the thesis titled *CareerNova AI: An Intelligent Career Intelligence
Platform*, submitted by Muhammad Hayat (222811), has been read and approved as meeting the
requirements for the degree of BS Computer Science.

Supervisor: [name] ______________________  External examiner: [name] ______________________

Head of Department: [name] ______________________

## Acknowledgements

[Write your acknowledgements here: supervisor, teachers, family, friends.]

---

## Abstract

Job seekers who want to understand the market must visit many separate websites: one for vacancies,
another for salaries, another for courses, and often none at all for how exposed a career is to
automation. This thesis presents **CareerNova AI**, a full-stack web platform that puts six tools in
one place: (1) predictive hiring analytics, (2) a global salary map, (3) an AI career copilot that
produces a 90-day learning roadmap together with real open vacancies, (4) a skill-gap analyser
that reads a resume and compares it with a job description, (5) an AI job-risk assessment that
estimates how exposed an occupation is to automation, and (6) a job-application assistant that
matches a resume to real vacancies, ranks them, and drafts tailored cover letters.

The system uses a React single-page frontend and a Python FastAPI backend with a SQLAlchemy
database (SQLite by default). The machine-learning parts use scikit-learn: a RandomForest
classifier combined with TF-IDF similarity search for risk assessment, TF-IDF cosine similarity and
a regex skill taxonomy for skill analysis, and linear regression for the hiring trend. Optional GPT
generation and live job APIs are additive: every feature still works without any key.

A central design rule of the project is **honesty about data**: the application shows real data or
says plainly that there is none, labels every estimate with a confidence level, and never invents
job listings or hiring numbers unless a developer explicitly switches demo data on. Model quality
was measured, not assumed. With leave-one-out validation on 110 labelled occupations, the risk model
agrees with its labels 94.5% of the time when an occupation's scores are known, and 58.2% (title
only) to 70.9% (title plus description) for occupations it has never seen, against a 48.2%
majority-class baseline. Skill extraction reached precision 98.7% and recall 93.8% on a held-out set of
30 hand-written test cases. The thesis also reports the limits of these results: small,
author-labelled datasets and a hiring forecast that cannot yet be validated.

**Keywords:** career intelligence, labour-market analytics, automation risk, skill gap analysis,
TF-IDF, RandomForest, FastAPI, React, job recommendation, cover-letter generation.

---

## Table of Contents

1. [Introduction](#chapter-1-introduction)
2. [Literature Review](#chapter-2-literature-review)
3. [System Analysis and Requirements](#chapter-3-system-analysis-and-requirements)
4. [System Design](#chapter-4-system-design)
5. [Implementation](#chapter-5-implementation)
6. [Testing and Evaluation](#chapter-6-testing-and-evaluation)
7. [Discussion](#chapter-7-discussion)
8. [Conclusion and Future Work](#chapter-8-conclusion-and-future-work)
9. [References](#references)
10. [Appendices](#appendices)

---

# Chapter 1: Introduction

## 1.1 Background

The labour market changes quickly. New roles appear, old ones shrink, pay moves differently in
different countries, and employers expect new skills every year. A person choosing or changing a
career has to answer several questions at once: *Is this role growing? What does it pay, here and
abroad? What must I learn? Could automation make this job smaller? Which vacancies fit me today?*

The information needed to answer these questions exists, but it is scattered. Vacancies are on job
boards, salary figures are in statistical reports and surveys, course catalogues are on learning
platforms, and research on automation is published in academic papers. A job seeker, especially a
fresh graduate, must collect and combine all of this by hand.

## 1.2 Problem Statement

There is no single, honest tool that lets a job seeker (a) see where hiring is heading for a role,
(b) compare pay across countries, (c) get a concrete learning plan, (d) measure the gap between
their resume and a specific job, (e) judge how exposed a role is to automation, and (f) move from
matching to applying with less manual effort. Many existing tools also blur the line between real
data and made-up illustration, which can mislead the person using them.

## 1.3 Objectives

The project had the following objectives:

1. **Predictive Hiring Analytics:** build a weekly hiring-trend view and a short forecast for a role,
   from real job postings that the system records itself.
2. **Global Salary Mapping:** present median pay, remote share, demand and growth for a role on an
   interactive world map, with an honest confidence level for every figure.
3. **AI Career Copilot:** generate a 90-day, personalised learning roadmap and show real open
   vacancies for the target role.
4. **Skill Gap Analyzer:** parse an uploaded resume, extract skills, and compare them with a job
   description.
5. **AI Job Risk Assessment:** estimate the automation exposure of an occupation (Low, Medium or High)
   with drivers, resilience tips and a confidence level.
6. **Autonomous Job Application Agent:** match a resume to real vacancies, rank them by fit, draft a
   tailored cover letter, and track applications in a queue, *without* automating submission.
7. **Quality and honesty:** measure model accuracy, label estimates, run on zero configuration, and
   be deployable.

## 1.4 Scope and Boundaries

**In scope:** the six modules above; user accounts (register, login, password reset); a dashboard;
a React web interface that works on phones and desktops; a REST API; automated tests; Docker and
cloud deployment files; and a written evaluation of the models.

**Deliberately out of scope:**

- *Automatic submission of applications.* Logging in to LinkedIn, Indeed or Glassdoor and applying on
  a user's behalf breaks those sites' terms of service. The application assistant therefore matches,
  ranks and drafts; the person reviews the draft and applies manually on the real posting.
- *Scraping.* The system uses job feeds that are published for public use and links to big job
  boards only as plain search links.
- *Employer-side tools* (a recruiter dashboard) and native mobile apps are left as future work.

## 1.5 Significance

- For **job seekers**, the tool saves the effort of combining several sources, and tells them how
  much to trust each number.
- For **students and teachers**, the project is a worked example of how to build a small ML-backed
  web product honestly: measure the model, report weak spots, and separate real data from estimates.
- For **developers**, the code shows a graceful-degradation pattern: each optional external service
  (GPT, Adzuna, SMTP) has a working local fallback, so the application never breaks for want of a key.

## 1.6 Organisation of the Thesis

Chapter 2 reviews related work and background. Chapter 3 states the requirements. Chapter 4 describes
the architecture, database and module design. Chapter 5 explains how each module was implemented.
Chapter 6 reports testing and the measured accuracy of the models. Chapter 7 discusses what was
achieved and what was not. Chapter 8 concludes and lists future work. The appendices list the API,
database schema, configuration and setup steps.

---

# Chapter 2: Literature Review

## 2.1 Labour-Market Analytics from Job Postings

Job postings are a widely used proxy for labour demand: counting the postings for a role over time
shows whether demand is rising or falling. Their main weakness is coverage. A job board lists only
part of the market, and the free boards used in this project (Remotive, RemoteOK, Arbeitnow, and
Jobicy for the Copilot) concentrate on remote, technology and business roles. Counts from a sample
are therefore a *trend within that sample*, not total hiring. CareerNova AI states this limit in the
interface and in the data note it returns with every hiring chart.

## 2.2 Automation Exposure of Occupations

Frey and Osborne (2017) estimated the probability that 702 US occupations could be computerised,
and found that a large share were at high risk. They did this by having experts label a subset of
occupations and then training a classifier on job characteristics such as perception and
manipulation, creative intelligence and social intelligence. Arntz, Gregory and Zierahn (2016)
argued that analysing *tasks* rather than whole occupations lowers the estimated share of jobs at
risk, because jobs differ in their mix of tasks. Both works inform the design of the risk module in
this project: occupations are described by a small set of task-type scores (routineness,
creativity, social, physical, data-driven) and labelled by judgement. As in Frey and Osborne, the
labels are expert estimates, not measurements; the thesis states this clearly (Section 6.3).

## 2.3 Text Mining for Resumes and Job Descriptions

Representing text as weighted term vectors and comparing them with cosine similarity is a standard
approach in information retrieval. Salton and Buckley (1988) surveyed term-weighting schemes,
including term frequency and inverse document frequency (TF-IDF). In this project TF-IDF is used in
two ways: to compare a resume with a job description, and to find the known occupation most similar
to an unseen job title. One practical observation from the implementation is that standard IDF
weighting behaves badly when only two documents are compared, because words that occur in *both*
documents receive a lower weight than words in one; plain (sublinear) term frequency is used
instead for the resume-to-job comparison (Section 5.5).

Skill extraction here is rule-based: a taxonomy of 81 skills is matched with word-boundary regular
expressions, aliases and guards. This is a light-weight substitute for named-entity recognition,
chosen because it is deterministic, needs no training data and can be evaluated directly
(Section 6.4).

## 2.4 Classification with Random Forests

Breiman (2001) introduced random forests, ensembles of decision trees trained on random subsets of
data and features, which work well on small tabular datasets, need little tuning, and capture
interactions between features. The scikit-learn library (Pedregosa et al., 2011) provides the
implementation used here. The project's training set is small (110 occupations), so evaluation uses
leave-one-out validation rather than a single train/test split.

## 2.5 Trend Forecasting

Hyndman and Athanasopoulos (2021) describe forecasting methods from simple benchmarks ("same as last
period", "average of the last few periods") to regression and exponential smoothing models, and
stress that a forecasting method is only useful if it beats such naive benchmarks. This principle is
applied in the project's evaluation script, which includes a rolling-origin backtest comparing the
straight-line forecast with two naive forecasts. At the time of writing, there was not enough
recorded data for that backtest to run (Section 6.5).

## 2.6 Large Language Models as an Optional Layer

Large language models such as GPT-3 (Brown et al., 2020) and its successors can write fluent,
personalised text from a prompt. They are attractive for cover letters and roadmaps, but they need a
paid key, can fail or be rate-limited, and may invent details. CareerNova AI therefore treats the
model as an *upgrade*: when a key is configured, the system asks the model for a roadmap or letter;
when it is missing or the call fails, a deterministic template engine, which still uses the real
matched and missing skills, produces the result.

## 2.7 Web Application Security

Stateless session tokens are commonly implemented with JSON Web Tokens (Jones, Bradley and Sakimura,
2015, RFC 7519). Passwords must be stored as slow, salted hashes; bcrypt (Provos and Mazières, 1999)
is a well-established choice. The project uses both, plus per-IP rate limiting on authentication
endpoints, security response headers, input validation and an ORM that parameterises SQL.

## 2.8 Gap in Existing Tools and Contribution

Individual tools exist for each task above, but they are separate products and many do not state the
quality or source of their numbers. The contribution of this project is not a new algorithm. It is an
**integrated, honest, reproducible system**: six modules in one application, real data wherever a
free source exists, an explicit register of which numbers are real, derived or estimated, and a
measured evaluation that reports weak spots.

---

# Chapter 3: System Analysis and Requirements

## 3.1 Stakeholders and Users

| Actor | Description | Access |
|---|---|---|
| **Visitor** | Anyone who opens the site without an account | Can use every analytical module in "demo mode"; cannot save a queue or profile |
| **Registered user** | A person who created an account | Everything above, plus saved resume profiles, saved roadmaps, a persistent application queue, career targets and a personalised dashboard |
| **System** | The backend | Fetches job feeds, records postings, refreshes caches, trains the risk model at start-up |
| **External services** | Job boards, World Bank, exchange-rate API, OpenAI, SMTP | Optional or free data and AI providers |

## 3.2 Functional Requirements

| ID | Requirement |
|---|---|
| FR1 | A user can register, log in, and reset a forgotten password by email link. |
| FR2 | A user can store a career target role and location, used to pre-fill forms. |
| FR3 | The system shows a weekly hiring trend and short forecast for a chosen role and location from recorded real postings, or states that data is insufficient. |
| FR4 | The system shows salary data for a role on a world map, with a typical range, confidence level and yearly growth, and a salary-over-time chart. |
| FR5 | The system generates a 90-day roadmap for a target role, personalised to known skills and weekly hours, and lists real open vacancies for that role. |
| FR6 | A user can upload a PDF, DOCX or TXT resume, or paste text, and the system extracts skills. |
| FR7 | The system compares a resume with a job description and reports a match score, matched skills, missing skills and recommended courses. |
| FR8 | The system estimates a role's automation risk (Low, Medium, High) with probability breakdown, drivers, resilience tips, a confidence level and the nearest known jobs it used. |
| FR9 | The system finds real vacancies for a role and place, ranks them against the resume, and shows their source. |
| FR10 | The system drafts a cover letter for a chosen job in a chosen tone and suggests resume bullets. |
| FR11 | A registered user can save a job to a queue, and mark it as applied, skipped or reopened. The same job never creates duplicate queue entries. |
| FR12 | The dashboard shows the user's own activity counts and a live market pulse (pay, hiring momentum, market movers). |
| FR13 | The system reports how much of its data is real, derived or estimated. |
| FR14 | Where a number is an estimate, the interface labels it. |

## 3.3 Non-Functional Requirements

| ID | Requirement | How it is addressed |
|---|---|---|
| NFR1 | **Zero-configuration start** | Every optional key has a local fallback; SQLite is created automatically. |
| NFR2 | **Honesty** | No sample data unless `DEMO_DATA_ENABLED=true`; estimates labelled with confidence. |
| NFR3 | **Security** | bcrypt, JWT, rate limiting, security headers, input validation, production refuses the default secret key. |
| NFR4 | **Resilience** | Each external feed fails independently, is cached, and never breaks a page. |
| NFR5 | **Usability** | Responsive layout with a mobile navigation drawer; toasts for errors; an error boundary prevents blank screens. |
| NFR6 | **Maintainability** | One router per module, business logic in services, typed schemas, linting and CI. |
| NFR7 | **Testability** | Isolated in-memory test database; tests for each backend module; Vitest for frontend units. |
| NFR8 | **Portability** | Docker images for both tiers, `docker-compose.yml`, and a Render blueprint. |
| NFR9 | **Compliance with site terms** | No scraping; credit and link-back to job boards; no automated submission. |

## 3.4 Use Cases

**UC1: Explore without an account.** The visitor opens the dashboard, picks a role, and views hiring,
salary and risk results. The system serves them with no login; the dashboard displays a banner
explaining that signing up saves progress.

**UC2: Find and draft an application.** The user uploads a resume, enters a target role and
optional location, and requests matches. The system returns ranked real vacancies. The user opens a
job, chooses a tone, and receives a cover letter and resume bullets. If logged in, the job is placed
in the queue as *drafted*. The user then applies on the real posting and marks it *applied*.

**UC3: Close a skill gap.** The user pastes a job description and uploads a resume. The system shows
the match score and missing skills, with a recommended course per missing skill.

**UC4: Plan a career move.** The user enters a current role, target role, known skills and weekly
hours. The system returns a week-by-week roadmap, real courses and credentials for the field, and
open vacancies for the role.

**UC5: Recover a password.** The user requests a reset; the system sends a time-limited link (or, in
development without SMTP, returns the token) and always answers with the same generic message so
that registered emails cannot be discovered.

## 3.5 Constraints and Assumptions

- Only free, keyless data sources are required. Adzuna and OpenAI are optional.
- Job boards publish *current* listings only, so history must be recorded by the system itself.
- The risk-model data is a small dataset labelled by the author; it is not a measurement of the
  real labour market.
- SQLite is adequate for a demonstration; real traffic would need PostgreSQL.

---

# Chapter 4: System Design

## 4.1 Architecture

CareerNova AI is a three-tier web application: a browser-based single-page application, a REST API
server, and a relational database, with external data and AI providers on the side.

```mermaid
flowchart LR
    subgraph Browser
        UI[React 18 SPA<br/>Vite, Tailwind, Recharts,<br/>react-simple-maps]
    end
    subgraph Server["FastAPI backend"]
        R[Routers<br/>auth, hiring, salary, copilot,<br/>skillgap, risk, autoapply, dashboard]
        S[Services<br/>forecasting, salary, roadmap,<br/>skill matcher, risk model,<br/>job service, cover letter,<br/>posting log, provenance]
        DB[(SQLAlchemy<br/>SQLite / PostgreSQL)]
    end
    subgraph External
        J[Job boards<br/>Remotive, RemoteOK,<br/>Arbeitnow, Jobicy, Adzuna]
        M[World Bank,<br/>exchange rates]
        O[OpenAI, optional]
        E[SMTP, optional]
    end
    UI -- "HTTPS JSON, JWT" --> R
    R --> S
    S --> DB
    S --> J
    S --> M
    S --> O
    R --> E
```

In development, Vite proxies `/api/*` to the backend at port 8000. In Docker, an nginx container
serves the built frontend and proxies `/api` to the backend container.

## 4.2 Backend Layering

| Layer | Folder | Responsibility |
|---|---|---|
| Entry point | `app/main.py` | Create the FastAPI app, CORS, security headers, error handlers, router wiring, health check |
| Configuration | `app/config.py` | Environment-driven settings with safe defaults; refuses the insecure secret key in production |
| Persistence | `app/database.py`, `app/models/db_models.py` | Engine, sessions, ORM tables, tiny forward-only column migration |
| Contracts | `app/models/schemas.py` | Pydantic request and response schemas |
| Routers | `app/routers/` | One file per module; thin; they validate, call services, return schemas |
| Services | `app/services/` | Business logic and machine learning |
| Utilities | `app/utils/` | Skills and job taxonomy; in-memory rate limiter |

Keeping routers thin and services pure makes the logic testable without HTTP and lets a heavier model
replace a lighter one without touching the API.

## 4.3 Database Design

```mermaid
erDiagram
    USERS ||--o{ RESUME_PROFILES : uploads
    USERS ||--o{ SAVED_ROADMAPS : generates
    USERS ||--o{ APPLICATION_LOG : tracks
    USERS ||--o{ INTERVIEW_PREPS : plans
    USERS {
        int id PK
        string full_name
        string email UK
        string hashed_password
        string target_role
        string target_location
        string reset_token
        datetime reset_token_expires
        datetime created_at
    }
    RESUME_PROFILES {
        int id PK
        int owner_id FK
        string filename
        text raw_text
        text extracted_skills
        datetime uploaded_at
    }
    SAVED_ROADMAPS {
        int id PK
        int owner_id FK
        string target_role
        text content_json
        string source
        datetime created_at
    }
    APPLICATION_LOG {
        int id PK
        int owner_id FK
        string job_title
        string company
        string location
        float match_score
        string status
        text cover_letter
        string apply_url
        datetime created_at
    }
    JOB_POSTINGS {
        int id PK
        string source_name
        string external_id
        string title
        string company
        string location
        bool remote
        string apply_url
        text search_text
        date posted_on
        date listed_on
        datetime first_seen
    }
```

Design points:

- `job_postings` is **not** owned by a user. It is the system's own record of real postings, with a
  unique constraint on `(source_name, external_id)` so each posting is stored once.
- `application_log.status` is one of `queued`, `drafted`, `applied` or `skipped` through the API (the
  model also reserves `interviewing`, `rejected` and `offered` for later use).
- `listed_on` is the posting date reported by the board, or the day the system first saw the posting
  if the board gave none; hiring counts use this date.
- `init_db()` creates all tables and then adds any model column missing from an older database file,
  so older local databases keep working.

## 4.4 API Design

The API is organised by module under `/api/*`, uses JSON, and returns clear error messages in a
single `detail` field. A global handler turns validation errors into one readable sentence, and an
unhandled-exception handler logs the stack trace server-side and returns a generic message (with CORS
headers attached so the browser shows the message instead of a "Network Error"). The complete list of
endpoints is in Appendix A.

Authentication uses a bearer token. Two dependencies exist: `get_current_user` (token required, 401
otherwise) and `get_current_user_optional` (anonymous allowed). Endpoints that work for visitors but
save extra data for logged-in users, such as drafting a cover letter or uploading a resume, use the
optional version.

## 4.5 Module Design

### 4.5.1 Hiring Analytics

```mermaid
flowchart TD
    A[Request: role, location, horizon] --> B[Fetch current listings from open job feeds, cached 30 min]
    B --> C[Record each unseen posting once in job_postings]
    C --> D[Select stored postings matching role and place]
    D --> E[Deduplicate same vacancy on several boards]
    E --> F[Count per full ISO week, oldest first]
    F --> G{Enough data?}
    G -- "less than 2 weeks or 3 postings" --> H[Say: not enough real data yet, suggest roles that have data]
    G -- "at least 2 weeks and 3 postings" --> I[Draw the real counts only: early data]
    G -- "at least 4 weeks and 10 postings" --> J[Fit straight line, forecast, 80% band, momentum label]
```

### 4.5.2 Salary Map

A layered model: official US wage figures at the base; a developer-survey ratio to scale 16
surveyed countries; a fitted pay-level estimate for the other 44 countries; a yearly growth rate
from World Bank inflation and GDP growth plus a role-growth assumption; an exchange-rate effect from
daily ECB rates; and an assumed range (about ±25% for surveyed countries, ±40% for estimates). Each
country point carries its `source`, `confidence` and a plain-language `basis`.

### 4.5.3 Career Copilot

Roadmap generation first tries the language model (if a key exists); otherwise it picks the curated
**field** that matches the target role (exact match, a listed role contained in the request, or the
field sharing the most distinctive words) and fills a seven-block, 13-week template (foundations, two
skill blocks, applied project, portfolio, interview preparation, job-ready polish) with real courses,
tools, projects and credentials for that field. If no field fits, a generic skills-gap template is
used. The page also asks the job service for real vacancies for the same role.

### 4.5.4 Skill Gap Analyzer

Two signals are combined: **skill coverage** (what share of the skills the job asks for the resume
contains) and **text similarity** (cosine similarity of term-frequency vectors of the two full
texts). Missing skills are mapped to recommended courses.

### 4.5.5 AI Job Risk Assessment

A RandomForest classifier is trained at start-up on 110 labelled occupations. A known occupation is
scored directly from its stored scores. An unseen occupation is compared with every known one by
title spelling and by description words; its scores are estimated from the five most similar
occupations, and the final answer averages the forest's view with a nearest-neighbour vote. The
response states its `basis`, its `confidence` and the `similar_jobs` it relied on.

### 4.5.6 Application Assistant

Sources are tried in order: Adzuna (if keyed), then the open feeds (Remotive, RemoteOK, Arbeitnow).
Listings are filtered by role words, filtered by place, deduplicated, scored against the resume with
the same engine as the Skill Gap Analyzer, and sorted by match score. Drafting a cover letter calls
the language model if available, otherwise a template that cites the real matched and missing skills.
A queue stores jobs with a status.

### 4.5.7 Dashboard and Data Provenance

The dashboard combines the user's own counts with a "market pulse" (pay, hiring momentum, market
movers) and a data-quality card. The data-quality figures are computed from a **register** in
`data_provenance.py`: every kind of data shown is listed with a status (`real`, `derived` or
`estimate`) and its source, so the percentages cannot drift from what the code does.

## 4.6 Security Design

| Threat | Countermeasure |
|---|---|
| Password theft | bcrypt with per-password salt; no plaintext stored; passwords need at least 8 characters with a letter and a number |
| Forged tokens | JWT signed with `SECRET_KEY` (HS256), 7-day expiry; the app refuses to start in production with the default key |
| Brute force | Per-IP sliding-window rate limits on register, login, forgot-password and reset-password |
| Account enumeration | Forgot-password always returns the same message; emails are normalised to lower case |
| Reset-link abuse | Random 32-byte URL-safe token, valid 30 minutes, cleared after use |
| Clickjacking, MIME sniffing, referrer leakage | `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`; HSTS in production |
| SQL injection | SQLAlchemy ORM with bound parameters |
| Malicious uploads | Extension check, 5 MB limit, 30-page limit for PDFs, text cap, clear 422 error for damaged files |
| Cross-origin abuse | CORS limited to configured origins |
| Information leakage | Unhandled errors return a generic message; stack traces only in server logs |

## 4.7 Graceful-Degradation Design

Every optional provider is wrapped so that failure means *fallback*, not *error*:

| Provider | If missing or failing |
|---|---|
| OpenAI | Roadmap and cover letter come from the template engine (`source: "template"`) |
| Adzuna | The free open job feeds are used |
| Open job feeds | The answer says no real vacancies were found and gives job-board search links; no invented jobs |
| World Bank / exchange rates | The built-in market model is used and the point is labelled accordingly |
| SMTP | The reset token is logged server-side and returned in the response only outside production |
| Recording of postings | Any failure is swallowed so the page that triggered it still works |

---

# Chapter 5: Implementation

## 5.1 Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React 18, Vite 5, React Router 6, Tailwind CSS 3 | Single-page application, routing, styling |
| Charts and maps | Recharts, react-simple-maps | Trend charts, world map |
| HTTP client | Axios | API calls with an interceptor that adds the bearer token |
| Backend | Python 3.11+, FastAPI, Uvicorn | REST API |
| Validation | Pydantic 2, pydantic-settings, email-validator | Schemas and settings |
| Database | SQLAlchemy 2, SQLite (default), PostgreSQL via `DATABASE_URL` | Persistence |
| Security | python-jose (JWT), bcrypt | Tokens and password hashing |
| ML and data | scikit-learn, NumPy, pandas | Models, similarity, regression |
| Resume parsing | pdfplumber, python-docx | PDF and DOCX text extraction |
| HTTP to providers | requests | Job feeds and public data |
| Optional AI | OpenAI Python SDK | Roadmaps and cover letters |
| Testing | pytest, httpx, Vitest, React Testing Library, jsdom | Backend and frontend tests |
| Quality | ruff, ESLint | Linting |
| Delivery | Docker, docker-compose, nginx, Render blueprint, GitHub Actions | Deployment and CI |

## 5.2 Project Structure

```
project/
├── backend/
│   ├── app/
│   │   ├── main.py, config.py, database.py, security.py
│   │   ├── models/      db_models.py, schemas.py
│   │   ├── routers/     auth, hiring, salary, copilot, skillgap, risk, autoapply, dashboard (+ interview_prep, salary_negotiation)
│   │   ├── services/    forecasting, salary, market_salary, roadmap(+fields), skill_matcher, resume_parser,
│   │   │                risk_service(+risk_data), job_service, coverletter_service, posting_log,
│   │   │                live_data, data_provenance, ai_client, email_service, us_wages, bls_projections, ...
│   │   └── utils/       taxonomy.py, rate_limit.py
│   ├── tests/           19 test modules + conftest.py
│   ├── evaluate_models.py, evaluation_data.py
│   ├── run.py, requirements.txt, Dockerfile, .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/       Landing, Login, Register, ForgotPassword, ResetPassword, NotFound,
│   │   │                Dashboard, HiringTrends, SalaryMap, Copilot, SkillGap, RiskAssessment, AutoApply, Settings
│   │   ├── components/  layout/ (AppLayout, Sidebar, Topbar), ui/ (Button, Card, Badge, Loader, ...), dashboard/
│   │   ├── context/     AuthContext, AuthModalContext, ResumeContext, ToastContext
│   │   ├── hooks/       useDebounce, useInterval, useLiveClock, useLocalStorage, useMediaQuery, useDocumentTitle
│   │   ├── api/client.js, utils/, test/
│   ├── Dockerfile, nginx.conf, vite.config.js, tailwind.config.js
├── .github/workflows/ci.yml
├── docker-compose.yml, render.yaml
└── README.md, EVALUATION.md, AUDIT_REPORT.md, DEPLOYMENT.md, VIVA_QA.md
```

## 5.3 Authentication and Account Management

`routers/auth.py` provides register, login, `GET /me`, `PATCH /me` (target role and location),
forgot-password and reset-password.

- **Registration** normalises the email to lower case, rejects duplicates (HTTP 409), hashes the
  password and returns a token and the user record.
- **Password hashing** (`security.py`) calls the `bcrypt` library directly. bcrypt only reads the
  first 72 bytes of a password, and newer bcrypt versions raise an error for longer input, so the
  code truncates to 72 bytes consistently for both hashing and checking. Hashes made earlier with a
  library that follows the same `$2b$` format still verify.
- **Tokens** are JWTs signed with HS256 whose subject is the user's email, valid for 7 days.
- **Rate limiting** (`utils/rate_limit.py`) is a small sliding-window limiter kept in process memory,
  keyed by client IP and bucket name. The current limits are deliberately relaxed for development
  (50 requests per window); the source comments note that a multi-instance deployment should move the
  counters to Redis behind the same interface.
- **Password reset** creates a 32-byte random token valid for 30 minutes, emails a link when SMTP is
  configured, and otherwise exposes the token to the response only outside production.

## 5.4 Module 1: Predictive Hiring Analytics

**Why recording is needed.** The free job boards show only listings that are *open now*, so there is
no free source of last year's numbers. The system therefore records every real posting it sees,
once, in the `job_postings` table (`posting_log.py`) and counts them later.

**Recording.** `record_postings` stores postings that have a source, an id and a title and are not
demo data. A posting is identified by `(source_name, external_id)`. Its `search_text` is the lower-cased
title, tags and the first 1,500 characters of the description, used for role matching. A failure
rolls back and is logged, never raised.

**Backfill rule.** A board's current feed contains only postings that are still open. When recording
starts, trusting every old posting would make the past look too quiet (older postings that already
expired are missing). The history therefore starts at most 28 days before recording began
(`BACKFILL_DAYS = 28`).

**Counting.** For a role and place, stored postings are filtered with the same role-word matching
used for vacancies, deduplicated (the same title and company in the same week counts once, even if
two boards list it), and counted per full Monday-to-Sunday week. The current, unfinished week is
left out so it cannot look like a sudden drop.

**Thresholds.**

| Constant | Value | Meaning |
|---|---|---|
| `EARLY_MIN_WEEKS` / `EARLY_MIN_POSTINGS` | 2 / 3 | Minimum to draw real counts (no forecast) |
| `MIN_WEEKS` / `MIN_POSTINGS` | 4 / 10 | Minimum for a forecast |
| `MAX_WEEKS` | 52 | Longest history used |

**Forecast.** With weekly counts *y₁…yₙ* and time *t = 0…n−1*, a linear regression
*ŷ = a + b·t* is fitted (`LinearRegression`). The forecast extends the line. The band is
*ŷ ± 1.28·σ*, where σ is the standard deviation of the residuals (1.28 is the z-value for a
nominal 80% interval under normal errors). The horizon, chosen in months (1 to 12), is converted to
weeks (× 4.345) and never exceeds the length of the history. Monthly growth is
*b / mean(last 4 weeks) × 100 × 4.345*, labelled **Accelerating** above +1.5%, **Cooling** below
−1.0%, else **Stable**.

**Top hiring companies.** Taken from live listings: companies with the most open vacancies for the
role, each linking to its newest real posting.

**Demo mode.** If, and only if, `DEMO_DATA_ENABLED=true`, a simulated 24-month history is produced
(linear trend plus a 12-month seasonal profile, adjusted slightly by live market signals). This path
exists for offline demonstrations and tests; the response flags it with `history_is_simulated: true`.

## 5.5 Module 2: Global Salary Mapping

`salary_service.get_salary_map` assembles a point for each of 60 countries and summarises them
(global median, average growth, trend label). The data-source label is `live` if any country uses
real job-board pay data, `live-growth` if real wage-growth data was used, otherwise `model`.

| Layer | Source | Status |
|---|---|---|
| United States median pay | US Bureau of Labor Statistics OEWS, May 2025 | real |
| US job outlook 2025 to 2035 | BLS Employment Projections | real |
| 16 surveyed countries | US pay × Stack Overflow 2025 developer-survey ratio | derived (medium confidence) |
| 44 other countries | US pay × fitted pay-level estimate | estimate (low confidence) |
| Yearly growth | World Bank inflation and GDP growth plus a role assumption | derived |
| Exchange-rate effect | ECB rates via Frankfurter, daily | real |
| Typical range | about ±25% (surveyed) or ±40% (estimated) around the median | estimate |

Because a single number can mislead, each point carries `confidence` and a `basis` sentence. The
trend endpoint returns the last 12 months, today, and the next 10 years for one country or the global
median. The page is an interactive world map built with react-simple-maps.

## 5.6 Module 3: AI Career Copilot

`roadmap_service.generate_roadmap` asks the language model for strict JSON (a summary and 6 to 8
week blocks) using the target role, known skills, weekly hours and, when a field is found, real
credentials to cite. If the model is unavailable or its output is not valid JSON, the template engine
runs.

**Field matching (`find_field`).** The request is normalised, then matched in three steps: exact
role; a listed role contained in the request ("Senior Data Scientist" contains "Data Scientist"); and
otherwise the field sharing the most distinctive words after removing generic words (such as
"engineer", "manager", "senior"). The response says when the match is not exact.

**Template roadmap.** Seven blocks over 13 weeks: foundations (with a skills audit that separates
skills the user already has from gaps), two skill blocks, an applied mini-project, a portfolio piece,
interview and networking preparation, and a job-ready block listing real credentials. The summary
adapts to weekly hours and warns that under 6 hours a week usually takes longer than 90 days.

**Vacancies.** `GET /api/copilot/vacancies` returns only real listings from Adzuna (if keyed),
Remotive, RemoteOK, Arbeitnow and Jobicy, each linking to the real posting, plus search links to
LinkedIn, Google Jobs and (for known countries) local boards. When a role is outside what the free
boards cover (for example nursing), the notice says so instead of showing unrelated jobs. Every real
posting it sees is also recorded for the hiring-trend module.

## 5.7 Module 4: Skill Gap Analyzer

**Resume parsing (`resume_parser.py`).** Accepts `.pdf`, `.docx` and `.txt`. It reads at most 5 MB
(one extra byte is read to detect oversize files without loading them), at most 30 PDF pages, and at
most 200,000 characters. DOCX tables are read, because many resume templates place the whole resume
in a table; merged cells are read once. Failures return clear messages: damaged or password-protected
PDF, scanned image with no text, empty file.

**Skill extraction (`skill_matcher.py`).** A taxonomy of **81 skills** is compiled into regular
expressions:

- word-boundary matching on lower-cased text, with an optional plural ("APIs", "dashboards");
- **aliases**, for example "JS", "K8s", "Postgres", "Power-BI", "sklearn", "GitHub Actions" for CI/CD;
- spaces matching line breaks, so a skill split across two lines of a pasted resume is found;
- **guards** for skills that are ordinary words or single letters (`Go`, `R`, `Node`, `ML`): these
  match only in unmistakable forms such as a capitalised item in a list ("Python, Go, Rust") so that
  "R&D", "ready to go" and "go to market" create no false skills;
- `.js` inside "Next.js" or "Vue.js" does not count as plain JavaScript.

**Match score.** Let *C* be the share of the job's skills found in the resume and *S* the cosine
similarity of the two texts (term-frequency vectors, English stop words removed, sublinear tf, no
IDF, at most 5,000 features). Then

> **score = 100 × (0.65 · C + 0.35 · S)**

If the job text contains none of the 81 skills, the coverage term is meaningless, so the score is
100 × S and a note says so. Missing skills (first six) are mapped to recommended courses from a
catalogue; a default course is used when no specific course is known. The weights are hand-chosen and
have not been validated against human judgement (Section 7.3).

## 5.8 Module 5: AI Job Risk Assessment

**Data (`risk_data.py`).** 110 occupations, each with five scores between 0 and 1 (routineness,
creativity, social, physical, data-driven), a one-sentence task description and a label (High 23,
Medium 34, Low 53). They cover all 65 job titles offered by the application plus 45 further
occupations. The scores and labels are the author's expert judgement.

**Model (`risk_service.py`).**

- Classifier: `RandomForestClassifier(n_estimators=300, max_depth=4, class_weight="balanced",
  random_state=42)`. Balanced weights are used because High-risk jobs are the minority and failing to
  warn is the worse mistake.
- Similarity for unseen jobs: the mean of (a) character n-gram (3 to 5) TF-IDF similarity between
  titles, which handles spelling variants such as "Sr. Data Entry Operator", and (b) word TF-IDF
  similarity between title plus description and each known occupation's text.
- Estimation: the five most similar occupations give similarity-weighted average scores; the forest
  predicts a probability vector from them; the neighbours' votes are divided by class frequency (so
  the largest class does not win by default); the final probability is the mean of the two.
- Confidence from the closest similarity *s*: `medium` if *s* ≥ 0.35, `low` if *s* ≥ 0.15, otherwise
  `very_low`; if *s* < 0.05 the title shares nothing with any known job and the system returns the
  data's overall average with an explicit note, rather than a made-up verdict.
- Output: level, probability breakdown, up to four **drivers** (for example "High share of routine,
  repeatable tasks"), up to three **resilience tips**, `basis` (`known_job` or `estimated`),
  `confidence`, `similar_jobs` and a note. The official US outlook for the occupation is attached
  from BLS projections when a category fits.

The cut-offs 0.35 and 0.15 come from the leave-one-out test described in Section 6.3.

## 5.9 Module 6: Autonomous Job Application Agent

**Sourcing (`job_service.py`).**

| Source | Notes |
|---|---|
| Adzuna API | Used when keys are set; results cached 5 minutes; country boards chosen from the location |
| Remotive | Whole feed fetched once and shared, cached 30 minutes; credit and link back kept |
| RemoteOK | Tech-heavy remote jobs; its legal notice entry is skipped; link points to RemoteOK as its terms require |
| Arbeitnow | Europe-focused, three pages per refresh |
| Jobicy | Per-role keyword search, cached 1 hour (Copilot vacancies) |

**Filtering and ranking.** Role words must appear in a listing, with listings ranked by tier (all words
in the title, then in title or tags, then anywhere), newest first within a tier. Place filtering
accepts aliases (for example Lahore and Karachi imply Pakistan; London implies the UK) and treats
"worldwide" listings as open to anyone. Duplicates (same title and company) are removed. Each listing
is then scored against the resume with the Skill Gap engine and sorted by score.

**Honesty rules.** If no real listing is found, the response says so, adds a notice, and returns
search links to real job boards; it does not invent jobs. The response's `data_source` is `live`,
`demo` (only when demo data is enabled) or `none`.

**Drafting (`coverletter_service.py`).** Matched and missing skills come from the Skill Gap engine.
With an AI key, the prompt asks for under 220 words, three short paragraphs, no clichés and no invented
experience. Without it, a template with three tones (professional, enthusiastic, concise) cites up to
four matched skills and names one skill the candidate is building. Resume bullet suggestions ask the
user to quantify real achievements and suggest a small project for the top missing skill.

**Queue semantics.** Drafting or saving the same job (same title, company and posting link) updates
one queue entry. A re-draft never downgrades `applied` or `skipped` back to `drafted`. Saving an
already-saved job returns `already_saved: true`. Status changes accept only the four allowed values
and only for the owner's items.

**Frontend page (`AutoApply.jsx`).** Four steps on one screen: (1) resume upload or paste (shared
with other modules through `ResumeContext`); (2) role, location, remote-only and result-count
criteria; (3) ranked jobs with match badge, source, salary where known, and per-job actions (draft a
cover letter, switch tone, copy, save to queue, open the posting); (4) the persistent queue with
Mark applied, Skip and Reopen. For visitors, queue features prompt for login. The page shows the data
source honestly: a "Live job boards" badge, a warning when sample data is in use, and the backend's
notice and job-board links when nothing real was found.

## 5.10 Dashboard

`GET /api/dashboard/summary` returns counts for resumes uploaded, roadmaps generated, applications
in the queue (queued or drafted) and applications sent (applied) for the signed-in user, and zeros for
visitors. `GET /api/dashboard/market-pulse` returns the focus role's global median pay, growth and
trend, hiring momentum, month-to-date pace when available, and "market movers": yearly pay growth for
eight tracked roles using only the built-in market model, so a refresh never fans out into many calls
to free APIs. The page refreshes every 30 seconds, while slow-changing charts reload at most every
five minutes.

## 5.11 Data Provenance and the Data-Quality Card

`data_provenance.REGISTER` lists every kind of data shown, with feature, item, status and source. Items
hidden by default (remote share and demand index by country, which have no free source) are excluded
from default figures. Advice such as tips and scripts is not counted as data. At the time of writing,
the register held 27 default items, of which **12 are real (44.4%)**, **10 derived (37.0%)** and
**5 estimates (18.5%)**, so 81.5% of the items shown are real or derived. The live
`/api/dashboard/data-quality` endpoint computes the same figures from the register, so they stay
consistent with the code.

## 5.12 Frontend Implementation

- **Routing.** `App.jsx` defines public routes (landing, login, register, forgot and reset password),
  an `/app` area inside `AppLayout` with the module pages, and a catch-all `NotFound`. Settings is
  wrapped in `ProtectedRoute`.
- **State.** Four React contexts: `AuthContext` (user, login, register, logout, token in
  `localStorage`), `AuthModalContext` (sign-up and login modals from any page), `ResumeContext`
  (resume text, filename and extracted skills, persisted in `localStorage` and shared across modules)
  and `ToastContext` (success, error and info notifications).
- **API client.** One Axios instance; a request interceptor attaches the bearer token; a helper
  `apiErrorMessage` turns server details or network failures into readable text.
- **Design system.** Reusable `Card`, `Button` (variants and loading state), `Badge`, `Loader`,
  `GaugeChart`, `FileDropzone`, `StatCard`, `LastUpdated`, `LiveClock`, `ErrorBoundary` and others on a
  dark, glow-accented Tailwind theme.
- **Resilience.** A top-level `ErrorBoundary` shows a recovery screen instead of a blank page; toasts
  surface API errors without blocking the rest of the page.
- **Responsive navigation.** The sidebar collapses into a slide-out drawer below the `md` breakpoint.
- **Document titles.** A `useDocumentTitle` hook keeps the browser tab in step with the current module.

## 5.13 Build, Deployment and Continuous Integration

- **Local run:** `python run.py` (backend, port 8000, auto-reload) and `npm run dev` (frontend,
  port 5173, proxying `/api`).
- **Docker:** `docker compose up --build` runs the backend and an nginx-served frontend; SQLite lives
  on a named volume. `SECRET_KEY` is mandatory in the compose file.
- **Cloud:** a `render.yaml` blueprint describes a Docker web service for the backend and a static
  site for the frontend. `DEPLOYMENT.md` also describes a VPS route with Caddy and a split-hosting route.
- **CI (`.github/workflows/ci.yml`):** on every push and pull request to `main`, one job installs the
  backend, runs `ruff` and `pytest`; another installs the frontend, runs ESLint and Vitest, and builds
  with Vite.
- **Pre-production checklist:** strong `SECRET_KEY`, correct `CORS_ORIGINS`, `ENVIRONMENT=production`,
  and a move to PostgreSQL before real traffic.

---

# Chapter 6: Testing and Evaluation

## 6.1 Testing Strategy

| Level | Tool | What it covers |
|---|---|---|
| Backend unit and API tests | pytest, httpx `TestClient` | 19 test modules covering authentication (including email flow and security), every analytical module, the application queue, dashboard counts, data provenance, open job feeds, recording of real postings, resume parsing, roadmap fields, US wage and BLS data |
| Isolation | In-memory SQLite per run (`conftest.py`) | Tests never touch `careernova.db` |
| Frontend unit tests | Vitest, React Testing Library, jsdom | Hooks `useDebounce`, `useInterval`, `useLocalStorage`; components `Badge`, `Button`, `LastUpdated`; helper `apiErrorMessage` |
| Static checks | ruff, ESLint | Style and common errors |
| Integration in CI | GitHub Actions | Lint, tests and a production build on every push |
| Model evaluation | `evaluate_models.py` | Accuracy of the risk model, skill extraction and (when data exists) the forecast |

Examples of behaviour the Auto-Apply tests assert: results are sorted by match score; remote-only
returns only remote jobs; a draft returns a cover letter, a source of `openai` or `template`, and a list
of bullet suggestions; the queue requires authentication; re-drafting the same job in three tones
leaves one queue entry; drafting a saved job upgrades it to `drafted`; re-drafting an `applied` job
keeps it `applied`; saving the same job twice is idempotent; invalid status values give 400 and unknown
items give 404; and the demo feed ages one day per calendar day while new postings appear over weeks.

**Limitation.** There are no end-to-end browser tests and no component tests for the full pages;
frontend tests cover hooks and a few primitives only.

## 6.2 What Is and Is Not a Trained Model

Before reporting accuracy it is important to say which parts are machine learning:

| Feature | Technique | Trained on data? | Accuracy measured |
|---|---|---|---|
| AI Job Risk | RandomForest + TF-IDF nearest neighbours | Yes (110 jobs) | Yes (Section 6.3) |
| Skill extraction | Regex taxonomy with aliases and guards | No (rule-based) | Yes (Section 6.4) |
| Skill match score | 65% coverage + 35% TF-IDF cosine | No (hand-chosen weights) | No |
| Hiring trend | Linear regression on real weekly counts | Fitted per query | Backtest ready; needs data (Section 6.5) |
| Salary map | Formula with official and survey anchors | No | Not applicable |
| Roadmap | Curated field templates (language model optional) | No | Not applicable |

## 6.3 Risk Model Evaluation

**Method.** Leave-one-out validation: for each of the 110 occupations, train on the other 109 and
predict the held-out one, giving 110 predictions none of which the model saw during training.

**Results (as reported by `evaluate_models.py` in `EVALUATION.md`).**

| Test | Accuracy |
|---|---|
| Baseline: always answer the most common class ("Low") | 48.2% |
| Job's scores known (model alone) | **94.5%** |
| Unseen job, title only | **58.2%** |
| Unseen job, title plus description | **70.9%** (optimistic, since the descriptions were written by the same author as the data) |

**Is the reported confidence meaningful?** For unseen jobs identified by title only:

| Reported confidence | Jobs | Accuracy |
|---|---|---|
| medium (a close known job exists) | 64 | 68.8% |
| low | 27 | 48.1% |
| very low (nothing close) | 19 | 36.8% |

Accuracy falls as confidence falls, so the confidence level carries real information: the system
tells the user when its answer is a rough guess.

**Weak spot.** For unseen jobs by title alone, only 6 of the 23 High-risk jobs were caught (26%).
Balancing the classes raised this from 4 of 23 (17%) at a small cost in overall accuracy. A job title
often says little about how routine the work is; asking the user for a short description is the best
remedy (accuracy rises to about 71%).

**Before and after.** A first version trained on 30 hand-written rows reached 86.7% when scores were
known but only about 30% for an unseen job (below the 43% always-"Low" baseline on that data). The
second version (110 jobs, similarity search, balanced classes) is the one evaluated above. The two
use different data, so the comparison shows the *idea* improved, not an exact gain.

**Critical caveat.** The labels are expert-judgement estimates written by the project author,
consistent in direction with published research such as Frey and Osborne (2017) but neither copied from
it nor measured. "Accuracy" therefore means *agreement with these labels*, not correctness about the
real labour market.

## 6.4 Skill Extraction Evaluation

**Method.** Precision (of the skills reported, how many were right), recall (of the skills really in
the text, how many were found) and F1, on hand-written test sentences. A **development set** of 37
cases was used while improving the extractor, so its score is optimistic. A **held-out set** of 30
cases was written after the extractor was finalised and never used to tune it; it is the honest score.

| Extractor | Set | Precision | Recall | F1 |
|---|---|---|---|---|
| Original (bare skill names only) | development | 94.1% | 67.4% | 78.5% |
| Current (aliases, plurals, guards) | development | 98.9% | 96.8% | 97.9% |
| Original | held-out | 95.9% | 86.4% | 90.9% |
| **Current** | **held-out** | **98.7%** | **93.8%** | **96.2%** |

**Known remaining errors:** word forms such as "Negotiated" or "Mentored" do not match "negotiation" or
"mentoring"; "project manager" does not count as project management; "wireframes" is missed; and
"PostgreSQL" also adds "SQL", which one test sentence did not expect.

**Bug found and fixed.** With only two documents, standard TF-IDF gave words that appear in both texts
a *lower* weight than words in one, pushing similar texts apart. Switching to plain (sublinear) term
frequency fixed this.

**Caveats.** The 67 test sentences were written by the same person who wrote the extractor, and only
81 skills can be detected. Treat the scores as indicative.

## 6.5 Hiring Forecast Evaluation

The evaluation script includes a rolling-origin backtest: from each cut-off it forecasts the next four
weeks and compares the straight line with two naive forecasts ("same as last week" and "average of the
last four weeks") using MAE and MAPE. The backtest needs at least eight full weeks and 20 postings for
a role. **It had not produced a result at the time of writing**, because recording of real postings is
recent. A forecast that does not beat the naive benchmarks adds no value and should be described that
way. The evaluation should be repeated once the application has recorded data for a couple of months.

## 6.6 Salary Map Evaluation

The salary map is a formula, not a trained model, so a fair evaluation compares its numbers for several
roles with an official source and reports the percentage differences. This comparison has not yet been
carried out and is listed under future work. The assumed ranges (±25% and ±40%) are bands, not measured
percentiles.

## 6.7 Summary of Results

- The risk model reproduces its labels **94.5%** of the time when scores are known and **58.2% to
  70.9%** for unseen jobs (baseline 48.2%).
- Close-match estimates were right about **69%** of the time, far-from-known ones about **37%**.
- Skill extraction achieves precision **98.7%** and recall **93.8%** on a held-out set of 30 cases
  (original method: 95.9% and 86.4%).
- The labels, test sentences and datasets are small and author-written; the next step is a larger,
  independently labelled dataset.

---

# Chapter 7: Discussion

## 7.1 Achievement of Objectives

| Objective | Status | Evidence |
|---|---|---|
| O1 Hiring analytics from real data | Achieved, with a stated limit | Postings are recorded and counted weekly; chart appears only with enough data; forecast is a straight-line trend that has not yet been backtested |
| O2 Salary map | Achieved | 60-country map with confidence labels; US figures are official, other countries derived or estimated |
| O3 Career copilot | Achieved | Curated field roadmaps plus real vacancies; optional language-model roadmap |
| O4 Skill gap | Achieved | Held-out F1 of 96.2% for extraction; match score formula implemented |
| O5 Risk assessment | Achieved, with a stated limit | Leave-one-out accuracy measured; labels are author judgement |
| O6 Application assistant | Achieved | Matching, ranking, drafting and queue; submission deliberately not automated |
| O7 Quality and honesty | Largely achieved | Real-or-nothing data policy, provenance register, tests, CI, Docker; frontend tests are limited |

## 7.2 Design Decisions and Their Reasons

- **Real data or an honest "no data".** A chart or listing made of invented numbers can mislead a
  person's career decisions. The system prefers showing an explanation to showing a fiction.
- **Recording postings instead of buying history.** Free sources give no history, so the system builds
  its own. The cost is that the chart is empty at first and grows with use.
- **Optional AI.** Making the language model additive keeps the product usable by anyone, free, and
  independent of an outside vendor's availability.
- **No auto-submission.** This respects job sites' terms and keeps a human in the loop for a decision
  with real consequences.
- **Measured accuracy.** Reporting leave-one-out results, a baseline, and the weak spots is more useful
  than a single flattering figure.

## 7.3 Limitations

1. **Author-labelled risk data.** The 110 labels and five scores are judgement, so accuracy measures
   agreement with the author, not the world.
2. **Small, author-written test sets.** Skill-extraction results (67 sentences in total) and the
   risk-model data may not generalise.
3. **Unvalidated hiring forecast.** It cannot yet be shown to beat naive forecasts.
4. **Sample bias of job boards.** The free boards mostly list remote, technology and business roles;
   roles such as nursing or teaching may never reach the data thresholds.
5. **Salary estimates.** For 44 countries pay is an estimate; the assumed range is not a measured
   percentile.
6. **Hand-chosen match-score weights** (0.65 and 0.35) have not been validated against human judgement.
7. **Rule-based skill extraction** detects only the 81 taxonomy skills and misses word forms.
8. **Infrastructure.** SQLite and an in-memory rate limiter suit a single instance; a multi-instance
   deployment needs PostgreSQL and a shared counter store. On some free hosting plans SQLite data can be
   lost on restart.
9. **Test coverage.** There are no end-to-end browser tests; frontend tests cover hooks and primitives.
10. **Documentation drift.** Some figures in the older project documents differ slightly (for example
    the number of surveyed countries, or a "40+ tests" statement). The code and this thesis should be
    treated as the reference, and the documents refreshed before submission.

## 7.4 Ethical and Privacy Considerations

- **Resume data** is personal. It is stored only for registered users, in the user's own records, and is
  not shared. Production use would need a privacy policy, a way to delete data, and encrypted storage.
- **Job-site terms.** Only published feeds are used, credit and link-back are kept, requests are cached
  to stay within fair use, and applications are never submitted automatically.
- **Fairness of the risk estimate.** An automation-risk label can discourage a person from a career. The
  interface therefore shows confidence, nearest known jobs and a note, and the thesis states that the
  labels are estimates. The result should be read as one input, not a verdict.
- **Generated text.** Cover letters may be written by a language model. The prompt forbids inventing
  experience, and the user reviews every draft before sending anything.

---

# Chapter 8: Conclusion and Future Work

## 8.1 Conclusion

This thesis presented CareerNova AI, an integrated career-intelligence platform built with React,
FastAPI, SQLAlchemy and scikit-learn. It brings six tools into one application, hiring analytics, a
salary map, a career copilot, a skill-gap analyser, an automation-risk assessment and a job-application
assistant, and applies one consistent rule to all of them: show real data, label estimates, and say
plainly when there is nothing to show. Each optional external service has a local fallback, so the
application runs with no configuration. The models were evaluated rather than assumed: the risk
model agrees with its labels 94.5% of the time when scores are known and 58.2% to 70.9% for unseen
occupations, against a 48.2% baseline, and skill extraction reached precision 98.7% and recall 93.8%
on held-out cases. The weak spots and the limits of the data were reported openly.

## 8.2 Future Work

Short term:

- Re-run the hiring backtest after months of recorded postings, and report whether the straight line
  beats the naive forecasts.
- Label the risk-model data from an independent source (for example published occupation-level
  automation scores) and re-measure accuracy.
- Compare salary-map figures with official sources for a set of roles and report the differences.
- Improve skill extraction for word forms (for example "negotiated"), and phrases such as "project
  manager".
- Add page-level and end-to-end frontend tests.

Longer term (carried over from the project proposal):

- An AI mock-interview simulator with voice input and feedback.
- A company-side recruiter dashboard.
- Native mobile applications.
- Verified digital certificates.
- True PDF export of roadmaps and cover letters (currently plain text).
- A move to PostgreSQL and a shared (Redis) rate limiter for multi-instance deployment.

---

# References

Arntz, M., Gregory, T. and Zierahn, U. (2016) *The Risk of Automation for Jobs in OECD Countries: A
Comparative Analysis*. OECD Social, Employment and Migration Working Papers, No. 189. Paris: OECD
Publishing.

Breiman, L. (2001) 'Random forests', *Machine Learning*, 45(1), pp. 5-32.

Brown, T. B. et al. (2020) 'Language models are few-shot learners', *Advances in Neural Information
Processing Systems*, 33.

Frey, C. B. and Osborne, M. A. (2017) 'The future of employment: How susceptible are jobs to
computerisation?', *Technological Forecasting and Social Change*, 114, pp. 254-280.

Hyndman, R. J. and Athanasopoulos, G. (2021) *Forecasting: Principles and Practice*. 3rd edn.
Melbourne: OTexts.

Jones, M., Bradley, J. and Sakimura, N. (2015) *JSON Web Token (JWT)*. RFC 7519. Internet
Engineering Task Force.

Pedregosa, F. et al. (2011) 'Scikit-learn: Machine learning in Python', *Journal of Machine Learning
Research*, 12, pp. 2825-2830.

Provos, N. and Mazières, D. (1999) 'A future-adaptable password scheme', *Proceedings of the USENIX
Annual Technical Conference (FREENIX Track)*.

Salton, G. and Buckley, C. (1988) 'Term-weighting approaches in automatic text retrieval',
*Information Processing and Management*, 24(5), pp. 513-523.

*Data sources named in the system (cite each with its access date):* US Bureau of Labor Statistics,
Occupational Employment and Wage Statistics (May 2025) and Employment Projections 2025-35; Stack
Overflow Developer Survey 2025; World Bank open data; European Central Bank exchange rates via
Frankfurter; Remotive, RemoteOK, Arbeitnow, Jobicy and Adzuna job APIs.

---

# Appendices

## Appendix A: API Endpoints

| Method and path | Auth | Purpose |
|---|---|---|
| `GET /api/health` | none | Database, AI, live-jobs and email status |
| `POST /api/auth/register` | none (rate limited) | Create account, returns token |
| `POST /api/auth/login` | none (rate limited) | Log in, returns token |
| `GET /api/auth/me` | required | Current user |
| `PATCH /api/auth/me` | required | Update target role and location |
| `POST /api/auth/forgot-password` | none (rate limited) | Send reset link |
| `POST /api/auth/reset-password` | none (rate limited) | Set new password with token |
| `GET /api/hiring/forecast` | none | Weekly hiring trend and forecast (`role`, `location`, `horizon` 1 to 12) |
| `GET /api/hiring/roles` | none | The 65 job titles |
| `GET /api/salary/map` | none | Salary map (`role`, `years_ahead` 0 to 10) |
| `GET /api/salary/trend` | none | Salary over time (`role`, `country_code`) |
| `POST /api/copilot/roadmap` | optional | 90-day roadmap; saved for logged-in users |
| `GET /api/copilot/vacancies` | none | Real vacancies for a role |
| `GET /api/copilot/roadmap/history` | optional | Last 10 saved roadmaps |
| `POST /api/skillgap/upload-resume` | optional | Extract text and skills; stored for logged-in users |
| `POST /api/skillgap/analyze` | none | Resume vs job description |
| `POST /api/risk/assess` | none | Automation risk of a job title |
| `POST /api/autoapply/match` | none | Ranked real vacancies for a resume |
| `POST /api/autoapply/draft` | optional | Cover letter and bullets; queued as drafted for logged-in users |
| `POST /api/autoapply/queue` | required | Save a job (idempotent) |
| `GET /api/autoapply/queue` | required | List the user's queue |
| `PATCH /api/autoapply/queue/{id}?status_value=` | required | Set `queued`, `drafted`, `applied` or `skipped` |
| `GET /api/dashboard/summary` | optional | User activity counts |
| `GET /api/dashboard/market-pulse` | optional | Pay, hiring momentum, market movers |
| `GET /api/dashboard/data-quality` | none | Real, derived and estimated shares |

The backend also exposes additional routers for interview preparation and salary negotiation, which
are outside the six core modules and are not described further in this thesis.

## Appendix B: Configuration Variables

| Variable | Default | Effect |
|---|---|---|
| `SECRET_KEY` | insecure dev value | JWT signing key; **required** when `ENVIRONMENT=production` |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 10,080 (7 days) | Token lifetime |
| `OPENAI_API_KEY` | none | Enables language-model roadmaps and letters |
| `OPENAI_MODEL` | `gpt-4o-mini` | Chat model used when a key is set |
| `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` | none | Enables Adzuna job data |
| `LIVE_DATA_ENABLED` | `true` | World Bank and exchange-rate data |
| `OPEN_JOB_FEEDS_ENABLED` | `true` | Remotive, RemoteOK, Arbeitnow (and Jobicy for Copilot) |
| `DEMO_DATA_ENABLED` | `false` | Sample jobs and simulated hiring history (demos and tests only) |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL` | none / 587 | Real password-reset emails |
| `ENVIRONMENT` | `development` | `production` enables HSTS and the secret-key check |
| `CORS_ORIGINS` | localhost:5173 | Allowed browser origins |
| `DATABASE_URL` | `sqlite:///./careernova.db` | Database; PostgreSQL supported |
| `VITE_API_BASE_URL` (frontend) | empty | Backend URL in production; empty uses the dev proxy |

## Appendix C: Setup and Run

Requirements: Python 3.11 or newer; Node.js 18 or newer.

```bash
# Backend
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            # Windows (macOS/Linux: cp .env.example .env)
python run.py                     # http://127.0.0.1:8000, API docs at /docs

# Frontend (second terminal)
cd frontend
npm install
npm run dev                       # http://localhost:5173

# Tests and model evaluation
cd backend
pytest
python evaluate_models.py         # prints the report and writes evaluation_report.md
cd ../frontend
npm test
npm run build

# Docker
SECRET_KEY=<a strong random value> docker compose up --build   # frontend on :80, API on :8000
```

## Appendix D: Data Provenance Register (summary)

| Feature | Item | Status |
|---|---|---|
| Hiring Trends | Weekly job-posting counts; top hiring companies; market adjustment signal | real |
| Hiring Trends | Hiring forecast | derived |
| Salary Map | US median salary; US job outlook; exchange-rate effect | real |
| Salary Map | Salary in 16 surveyed countries; yearly growth; trend label; salary-over-time chart | derived |
| Salary Map | Salary in 44 other countries; typical range | estimate |
| Career Copilot | Roadmap resources and credentials; in-demand skills; real vacancies | real |
| Career Copilot | Hours to become job-ready | estimate |
| Skill Gap | Skills in your resume; match score | derived |
| Skill Gap | Skills required for a target role | estimate |
| AI Risk | Official job outlook | real |
| AI Risk | AI risk score | estimate |
| Auto-Apply | Job listings and apply links | real |
| Auto-Apply | Resume match score | derived |
| Salary Negotiation | Median salary and range | derived |
| Dashboard | Your own activity counts | real |
| Dashboard | Market pulse | derived |

Hidden by default and excluded from the totals: remote share by country and demand index by country
(both estimates, with no free source).

## Appendix E: Glossary

| Term | Meaning |
|---|---|
| **TF-IDF** | Term frequency weighted by inverse document frequency; a way to turn text into numbers |
| **Cosine similarity** | A measure of how alike two term vectors are, from 0 (nothing in common) to 1 (identical direction) |
| **RandomForest** | An ensemble of decision trees whose votes are combined |
| **Leave-one-out validation** | Train on all rows but one, predict that one, repeat for every row |
| **Precision / recall / F1** | Share of reported items that are right / share of true items found / their harmonic mean |
| **Class weight (balanced)** | Giving each class equal total weight when training, so minority classes are not ignored |
| **JWT** | JSON Web Token, a signed token that proves who a user is |
| **bcrypt** | A slow, salted password-hashing function |
| **CORS** | Browser rule controlling which websites may call an API |
| **Graceful degradation** | Falling back to a simpler working behaviour when an optional part is unavailable |
| **Provenance** | The recorded origin of a piece of data |
