"""
Synthetic-but-realistic datasets that stand in for the live data sources
named in the proposal (LinkedIn Jobs API, Glassdoor, O*NET, 2 years of
historical hiring data). Everything here is deterministic (fixed seed) so
numbers are stable across restarts, and every generator is pure/offline so
the app needs no external accounts to demonstrate real functionality.

Swap-in path to live data: replace `hiring_history_for_role()` with a call
to a jobs API of your choice, and `job_seed_listings()` with
`app/services/job_service.py`'s Adzuna client (already wired, just needs
ADZUNA_APP_ID / ADZUNA_APP_KEY in .env).
"""
from __future__ import annotations

import hashlib
import math
import random
from datetime import date, datetime, timedelta, timezone

from app.utils.taxonomy import COMPANIES, COUNTRIES, JOB_TITLES

MONTHS = 24


def _seeded_random(*parts: str) -> random.Random:
    key = "|".join(parts)
    seed = int(hashlib.sha256(key.encode()).hexdigest(), 16) % (2**32)
    return random.Random(seed)


def _utc_today() -> date:
    return datetime.now(timezone.utc).date()


# Month 0 of the hiring series. Every calendar month after this has its own
# fixed value, so as real time passes the chart rolls forward by itself: a new
# month appears on the right, the oldest drops off the left, and the months in
# between never change.
HIRING_BASE_MONTH = 2024 * 12 + 1  # January 2024


def hiring_history_for_role(role: str, location: str = "Global", as_of: date | None = None) -> list[float]:
    """The last 24 *completed* calendar months of hiring-post counts (trend +
    seasonality + noise), ending with the month before `as_of` (default: today).

    Values are tied to real calendar months, not to list positions, so the
    series moves forward with the calendar instead of being frozen."""
    today = as_of or _utc_today()
    rnd = _seeded_random("hiring", role.lower(), location.lower())
    base = 60 + rnd.randint(0, 140)
    monthly_growth = rnd.uniform(-0.004, 0.012)  # some roles cooling, most growing
    seasonal_amp = rnd.uniform(5, 20)
    noise = rnd.uniform(4, 12)
    phase = rnd.uniform(0, 2 * math.pi)

    this_month = today.year * 12 + today.month
    values = []
    for abs_month in range(this_month - MONTHS, this_month):
        k = abs_month - HIRING_BASE_MONTH
        month_of_year = (abs_month - 1) % 12
        level = base * (1 + monthly_growth) ** k
        seasonal = seasonal_amp * math.sin(2 * math.pi * month_of_year / 12 + phase)
        month_noise = _seeded_random("hiring-noise", role.lower(), location.lower(), str(abs_month)).gauss(0, noise)
        values.append(max(0.0, round(level + seasonal + month_noise, 1)))
    return values


def top_hiring_companies_for_role(role: str, location: str = "Global", as_of: date | None = None) -> list[dict]:
    """Top hiring companies. Which companies appear is stable; their open-role
    counts and hiring trends shift every day (a day-seeded drift), so the list
    keeps moving like a real job board instead of showing the same numbers."""
    today = as_of or _utc_today()
    rnd = _seeded_random("companies", role.lower(), location.lower())
    picks = rnd.sample(COMPANIES, k=5)
    results = []
    for c in picks:
        base_roles = rnd.randint(3, 42)
        base_trend = rnd.uniform(-15, 45)
        drift = _seeded_random("companies-day", role.lower(), location.lower(), c, today.isoformat())
        results.append({
            "company": c,
            "open_roles": max(1, base_roles + drift.randint(-3, 4)),
            "hiring_trend_pct": round(base_trend + drift.uniform(-3.0, 3.0), 1),
        })
    results.sort(key=lambda r: r["open_roles"], reverse=True)
    return results


def _stable_hash(text: str) -> int:
    """A hash that is always non-negative and stable across process restarts.
    (Python's built-in hash() is randomized per-process for strings, and can
    be negative -- neither of which is safe for deterministic seed data.)"""
    digest = hashlib.sha256(text.encode()).hexdigest()
    return int(digest, 16)


# Approximate US base median salaries (USD/yr), anchored to widely-reported
# 2025 industry survey ranges (Levels.fyi / Glassdoor / BLS public figures)
# rather than a pure hash, so numbers land in a realistic, defensible band
# even in demo mode. Unlisted roles fall back to a bounded hash-based
# estimate so the app still returns a plausible figure for any input.
ROLE_BASE_SALARY_USD: dict[str, int] = {
    # Software & engineering
    "software engineer": 136000, "frontend developer": 115000, "backend developer": 125000,
    "full stack developer": 122000, "mobile app developer": 118000, "game developer": 105000,
    "embedded systems engineer": 120000, "blockchain developer": 145000,
    # Data science & AI
    "data scientist": 140000, "data analyst": 85000, "data engineer": 138000,
    "machine learning engineer": 155000, "ai engineer": 150000,
    "business intelligence analyst": 92000, "statistician": 100000, "research scientist": 135000,
    # Business & systems analysis
    "business analyst": 82000, "systems analyst": 88000,
    # Cyber security
    "cybersecurity analyst": 110000, "penetration tester": 118000, "security engineer": 135000,
    "information security manager": 150000,
    # IT & infrastructure
    "it support specialist": 55000, "it manager": 125000, "systems administrator": 85000,
    "network engineer": 92000, "cloud engineer": 132000, "cloud architect": 160000,
    "devops engineer": 135000, "site reliability engineer": 145000, "database administrator": 98000,
    "solutions architect": 150000, "qa engineer": 90000, "technical support engineer": 70000,
    # Product & project
    "product manager": 135000, "project manager": 95000, "scrum master": 100000, "program manager": 125000,
    # Design
    "ui/ux designer": 95000, "graphic designer": 60000, "product designer": 110000,
    # Marketing & content
    "digital marketing specialist": 68000, "seo specialist": 62000, "content writer": 55000,
    "social media manager": 65000, "marketing manager": 105000, "technical writer": 80000,
    # Finance & accounting
    "financial analyst": 85000, "accountant": 65000, "investment analyst": 110000, "auditor": 78000,
    # People, ops & sales
    "hr generalist": 65000, "recruiter": 62000, "operations manager": 90000, "supply chain analyst": 75000,
    "sales executive": 75000, "account manager": 78000, "customer support specialist": 48000,
    "customer success manager": 85000, "management consultant": 120000,
    # Engineering (non-software) & other
    "civil engineer": 88000, "mechanical engineer": 90000, "electrical engineer": 98000,
    "teacher": 58000, "registered nurse": 82000,
}


def _role_base_salary(role: str) -> int:
    key = role.lower().strip()
    if key in ROLE_BASE_SALARY_USD:
        return ROLE_BASE_SALARY_USD[key]
    for k, v in ROLE_BASE_SALARY_USD.items():
        if k in key or key in k:
            return v
    # Unknown role: bounded, deterministic estimate within the observed
    # range of the anchored roles above (48k-155k) rather than an
    # unbounded hash, so it still reads as a believable salary.
    lo, hi = min(ROLE_BASE_SALARY_USD.values()), max(ROLE_BASE_SALARY_USD.values())
    return lo + (_stable_hash(key) % (hi - lo))


def salary_points_for_role(role: str) -> list[dict]:
    """Median salary + remote share + demand index per country for a role,
    derived from a real-world-anchored US base (see ROLE_BASE_SALARY_USD)
    scaled by each country's cost-of-living index."""
    role_base = _role_base_salary(role)
    points = []
    for c in COUNTRIES:
        local_rnd = _seeded_random("salary", role.lower(), c["code"])
        cost_index = c.get("cost_index", 0.5)
        median = role_base * cost_index * local_rnd.uniform(0.85, 1.2)
        points.append({
            "country": c["country"],
            "country_code": c["code"],
            "lat": float(c["lat"]),
            "lon": float(c["lon"]),
            "median_salary_usd": max(0.0, round(median, -2)),
            "remote_share_pct": round(local_rnd.uniform(15, 75), 1),
            "demand_index": round(local_rnd.uniform(0.2, 1.0), 2),
        })
    return points


def job_seed_listings(role: str, location: str | None, remote_only: bool, limit: int = 30, as_of: date | None = None) -> list[dict]:
    """A bundled, realistic pool of job listings used when no live jobs API key is set.

    The feed moves with the calendar like a real job board: every listing ages by
    one day each day, and when a listing reaches the end of its life a *new* one
    (new company, salary and description) takes its place, posted "today"."""
    today = as_of or _utc_today()
    day = today.toordinal()
    role_key = role.lower()
    loc_key = (location or "any").lower()
    locations_pool = [c["country"] for c in COUNTRIES]
    where = (location or "").strip()
    place_given = where.lower() not in {"", "any", "global", "worldwide", "anywhere", "remote"}
    listings = []
    for i in range(limit):
        slot = _seeded_random("jobs-slot", role_key, loc_key, str(i))
        period = slot.randint(10, 28)  # days a listing stays on the board
        phase = slot.randint(0, period - 1)
        age = (day - phase) % period  # days since it was posted
        cycle = (day - phase) // period  # which listing currently fills this slot

        rnd = _seeded_random("jobs-item", role_key, loc_key, str(i), str(cycle))
        remote = remote_only or rnd.random() < 0.4
        picked = rnd.choice(locations_pool)
        # If the person asked for a place, every on-site demo listing is in that place; a random
        # country is only used when no place was given.
        loc = "Remote" if remote else (where if place_given else picked)
        company = rnd.choice(COMPANIES)
        salary = 40000 + (_stable_hash(role_key) % 50000) * rnd.uniform(0.8, 1.3)
        job_id = hashlib.md5(f"{role}-{company}-{i}-{cycle}".encode()).hexdigest()[:10]
        listings.append({
            "id": job_id,
            "title": role,
            "company": company,
            "location": loc,
            "remote": remote,
            "salary_usd": round(salary, -2),
            "description": _synthetic_description(role, rnd),
            "apply_url": f"https://careernova-demo-jobs.example.com/jobs/{job_id}",
            "posted_days_ago": age,
            "posted_on": (today - timedelta(days=age)).isoformat(),
            "source": "demo",
        })
    return listings


def _synthetic_description(role: str, rnd: random.Random) -> str:
    from app.utils.taxonomy import SKILLS_TAXONOMY

    skills = rnd.sample(SKILLS_TAXONOMY, k=6)
    seniority = rnd.choice(["Junior", "Mid-level", "Senior"])
    return (
        f"{seniority} {role} needed to join a growing product team. "
        f"You'll work closely with cross-functional stakeholders on real-world "
        f"problems. Required / preferred skills: {', '.join(skills)}. "
        f"We value clear communication, ownership, and a bias for shipping."
    )


def risk_training_dataset() -> list[dict]:
    """The AI-automation-risk training data. It now lives in risk_data.py (110 jobs with task
    descriptions); this function is kept so older imports keep working."""
    from app.services.risk_data import risk_rows

    return risk_rows()
