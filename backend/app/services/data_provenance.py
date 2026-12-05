"""
Data provenance: an honest, checkable register of every kind of data the app shows, and where it
comes from. The percentages the app reports (see GET /api/dashboard/data-quality) are computed from
this list, so they cannot drift from what is actually in the code: change the data, change the list.

Statuses
--------
  real       copied or fetched from a named source (official statistics, live job boards, exchange
             rates), recorded from real postings, or the user's own data.
  derived    calculated from real inputs with a documented formula (a forecast on real counts,
             real US pay scaled to other countries...). Only as good as the formula.
  estimate   a judgement or rough model with no source behind the number.

`hidden` means the item is not shown unless the person asks for it (so it is left out of the
default figures).

Tips, scripts and interview questions are advice, not data, so they are NOT counted.
"""
from __future__ import annotations

# (feature, item, status, source / how it is made, hidden_by_default)
REGISTER: list[tuple[str, str, str, str, bool]] = [
    # Hiring Trends
    ("Hiring Trends", "Weekly job-posting counts", "real",
     "Postings recorded from Remotive, RemoteOK and Arbeitnow", False),
    ("Hiring Trends", "Hiring forecast", "derived", "Trend model fitted to the real weekly counts", False),
    ("Hiring Trends", "Top hiring companies", "real", "Companies with open vacancies on the live job boards", False),
    ("Hiring Trends", "Market adjustment signal", "real", "World Bank unemployment and GDP growth", False),
    # Salary Map
    ("Salary Map", "United States median salary", "real", "US Bureau of Labor Statistics OEWS, May 2025", False),
    ("Salary Map", "United States job outlook", "real", "BLS Employment Projections 2025-35", False),
    ("Salary Map", "Exchange-rate effect on pay", "real", "ECB rates via Frankfurter, updated daily", False),
    ("Salary Map", "Salary in the 16 surveyed countries", "derived",
     "Official US pay x Stack Overflow 2025 developer-survey ratio", False),
    ("Salary Map", "Salary in the other 44 countries", "estimate",
     "Official US pay x a fitted pay-level estimate (no survey data)", False),
    ("Salary Map", "Yearly pay growth", "derived", "World Bank inflation and GDP growth plus a role-growth assumption", False),
    ("Salary Map", "Rising / Stable / Cooling trend", "derived", "From the yearly pay growth", False),
    ("Salary Map", "Typical salary range", "estimate", "A +-25% / +-40% rule around the median", False),
    ("Salary Map", "Salary-over-time chart", "derived", "The salary model run for past months and future years", False),
    ("Salary Map", "Remote share by country", "estimate", "Rough model by job type (no free source)", True),
    ("Salary Map", "Demand index by country", "estimate", "Rough model plus labour-market signals", True),
    # Career Copilot
    ("Career Copilot", "Roadmap stages, resources and certifications", "real",
     "Hand-written from real courses, certifications and licensing bodies", False),
    ("Career Copilot", "In-demand skills for the role", "real", "Counted from live job postings", False),
    ("Career Copilot", "Real vacancies for the role", "real", "Live job boards", False),
    ("Career Copilot", "Hours to become job-ready", "estimate", "Rough community-typical ranges", False),
    # Skill Gap
    ("Skill Gap", "Skills found in your resume", "derived", "Your own text matched against a skills list", False),
    ("Skill Gap", "Skills required for a target role", "estimate", "Hand-built skill lists per role", False),
    ("Skill Gap", "Match score", "derived", "Overlap of your skills and the required skills", False),
    # AI Risk
    ("AI Risk Assessment", "AI risk score", "estimate", "Model trained on a small set of hand-labelled jobs", False),
    ("AI Risk Assessment", "Official job outlook", "real", "BLS Employment Projections 2025-35", False),
    # Auto-Apply
    ("Auto-Apply", "Job listings and apply links", "real", "Live job boards (Remotive, RemoteOK, Arbeitnow, Adzuna)", False),
    ("Auto-Apply", "Resume match score", "derived", "Your resume against the real job description", False),
    # Salary Negotiation
    ("Salary Negotiation", "Median salary and typical range", "derived", "The same real-data engine as the Salary Map", False),
    # Dashboard
    ("Dashboard", "Your own activity counts", "real", "Your own saved resumes, roadmaps and applications", False),
    ("Dashboard", "Market pulse", "derived", "Salary Map and Hiring Trends figures", False),
]


def summary() -> dict:
    """Counts and percentages, computed from the register (hidden items are left out of the defaults)."""
    shown = [r for r in REGISTER if not r[4]]
    total = len(shown)
    by = {"real": 0, "derived": 0, "estimate": 0}
    for _, _, status, _, _ in shown:
        by[status] += 1

    def pct(n: int) -> float:
        return round(100 * n / total, 1) if total else 0.0

    features: dict[str, dict] = {}
    for feature, item, status, source, hidden in REGISTER:
        f = features.setdefault(feature, {"feature": feature, "items": [], "real": 0, "derived": 0, "estimate": 0})
        f["items"].append({"item": item, "status": status, "source": source, "hidden_by_default": hidden})
        if not hidden:
            f[status] += 1
    for f in features.values():
        n = f["real"] + f["derived"] + f["estimate"]
        f["real_or_derived_pct"] = round(100 * (f["real"] + f["derived"]) / n, 1) if n else 0.0

    return {
        "items_counted": total,
        "real": by["real"],
        "derived": by["derived"],
        "estimate": by["estimate"],
        "real_pct": pct(by["real"]),
        "real_or_derived_pct": pct(by["real"] + by["derived"]),
        "estimate_pct": pct(by["estimate"]),
        "features": list(features.values()),
        "definitions": {
            "real": "Taken from a named source (official statistics, live job boards, exchange rates), recorded from real postings, or your own data.",
            "derived": "Calculated from real inputs with a documented formula; only as good as the formula.",
            "estimate": "A judgement or rough model with no source behind the number.",
        },
        "note": (
            "Counted per kind of data shown, not per number on screen. Items hidden by default are left out. "
            "Tips, scripts and interview questions are advice, not data, and are not counted."
        ),
    }
