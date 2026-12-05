"""
Autonomous Job Application Agent — job sourcing + matching half.

Job sourcing has two modes:
  - Live mode: if ADZUNA_APP_ID / ADZUNA_APP_KEY are set, pulls the newest real
    listings from the Adzuna Jobs API (a legitimate public jobs API with an
    application process, unlike LinkedIn/Indeed which prohibit automated
    login and application bots in their terms of service). Results are cached
    for a few minutes so the page can refresh itself without hammering the API.
  - Demo mode (default, zero config): draws from the bundled listings in
    `seed_data.job_seed_listings`. The demo feed also moves with the calendar:
    listings age day by day and new ones appear, like a real job board.
    Every downstream feature - matching, cover letters, the application
    queue - is exercised exactly as it would be with live data.

Every listing is scored against the user's resume with the same
skill-matching engine used by the Skill Gap Analyzer, so results are
ranked by genuine fit, not just recency.
"""
from __future__ import annotations

from datetime import datetime, timezone

import html
import re
from urllib.parse import quote

import requests

from app.config import get_settings
from app.services import live_data
from app.services.seed_data import job_seed_listings
from app.services.skill_matcher import analyze_gap, extract_skills

settings = get_settings()

ADZUNA_BASE = "https://api.adzuna.com/v1/api/jobs"
JOBS_TTL = 5 * 60  # seconds a live search is reused before asking Adzuna again

# ---- Real, keyless job boards: Remotive + Arbeitnow -----------------------------
# Used when Adzuna keys are not set, before falling back to the demo feed.
#  * Remotive: remote jobs worldwide. Its terms ask API users to credit Remotive and
#    link back to the posting (apply_url and source_name do that) and not to poll
#    often, so the whole feed is fetched once per OPEN_FEEDS_TTL and shared by every
#    search. Its server-side filters are unreliable, so we filter here.
#  * Arbeitnow: Europe-focused jobs, free API, no key.
REMOTIVE_URL = "https://remotive.com/api/remote-jobs"
ARBEITNOW_URL = "https://www.arbeitnow.com/api/job-board-api"
# RemoteOK: remote jobs worldwide, tech-heavy (data, engineering, design, marketing). Its terms
# require a visible "follow" link back to the posting on RemoteOK and crediting it as the source,
# which is what apply_url + source_name ("via RemoteOK") do. The first element of its response is
# a legal notice, not a job.
REMOTEOK_URL = "https://remoteok.com/api"
OPEN_FEEDS_TTL = 30 * 60
# Jobicy: remote jobs across many fields (marketing, sales, support, finance, HR, design...), free and
# keyless, with a server-side keyword search. Its feed asks users to keep the posting link, which
# apply_url does. One request per role, reused for an hour so we stay well inside fair use.
JOBICY_URL = "https://jobicy.com/api/v2/remote-jobs"
JOBICY_TTL = 60 * 60
ARBEITNOW_PAGES = 3  # ~100 jobs per page
MAX_DESCRIPTION_CHARS = 6000
_HEADERS = {"User-Agent": "CareerNovaAI/1.0"}
_TAG_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")
# Seniority words say nothing about the field, so they don't have to appear in a listing.
_IGNORED_ROLE_WORDS = {"a", "an", "and", "the", "of", "for", "senior", "junior", "lead", "principal", "staff", "intern"}
_LOCATION_ALIASES = {
    "united states": ("usa", "u.s."),
    "usa": ("united states",),
    "us": ("usa", "united states"),
    "united kingdom": ("uk", "england"),
    "uk": ("united kingdom", "england"),
    "germany": ("deutschland",),
    # A city also matches listings that only name its country.
    "london": ("uk", "united kingdom", "england"),
    "manchester": ("uk", "united kingdom", "england"),
    "birmingham": ("uk", "united kingdom", "england"),
    "edinburgh": ("uk", "united kingdom", "scotland"),
    "berlin": ("germany", "deutschland"),
    "munich": ("germany", "deutschland"),
    "lahore": ("pakistan",),
    "karachi": ("pakistan",),
    "islamabad": ("pakistan",),
    "dubai": ("uae", "united arab emirates"),
}


def _days_ago(created: str | None) -> int:
    """Whole days since an Adzuna `created` timestamp (0 if missing / unparsable)."""
    if not created:
        return 0
    try:
        posted = datetime.fromisoformat(created.replace("Z", "+00:00"))
        if posted.tzinfo is None:
            posted = posted.replace(tzinfo=timezone.utc)
        return max(0, (datetime.now(timezone.utc) - posted).days)
    except ValueError:
        return 0


def _adzuna_listings(role: str, location: str | None, remote_only: bool, limit: int) -> list[dict]:
    """One Adzuna search, newest first. Raises on any failure (the cache wrapper handles it)."""
    # A supported country name/code in the location box picks that country's job board;
    # anything else is searched as a place name on the US board, as before.
    code = live_data._location_code(location or "") or _CITY_COUNTRY.get((location or "").strip().lower())
    country = code.lower() if code in live_data.ADZUNA_CURRENCY else "us"
    params = {
        "app_id": settings.ADZUNA_APP_ID,
        "app_key": settings.ADZUNA_APP_KEY,
        "results_per_page": limit,
        "what": f"{role} remote" if remote_only else role,
        "sort_by": "date",  # newest postings first
        "content-type": "application/json",
    }
    # A whole country needs no "where"; a city (London) does, on that country's board.
    is_country = bool(live_data._location_code(location or ""))
    if location and not (is_country and code in live_data.ADZUNA_CURRENCY):
        params["where"] = location
    resp = requests.get(f"{ADZUNA_BASE}/{country}/search/1", params=params, timeout=8)
    resp.raise_for_status()
    data = resp.json()

    listings = []
    for item in data.get("results", []):
        days = _days_ago(item.get("created"))
        listings.append({
            "id": str(item.get("id")),
            "title": item.get("title", role),
            "company": (item.get("company") or {}).get("display_name", "Unknown company"),
            "location": (item.get("location") or {}).get("display_name", location or "Unspecified"),
            "remote": "remote" in (item.get("title", "") + item.get("description", "")).lower(),
            "salary_usd": item.get("salary_min"),
            "description": item.get("description", ""),
            "apply_url": item.get("redirect_url", "#"),
            "posted_days_ago": days,
            "posted_on": (item.get("created") or "")[:10] or None,
            "source": "live",
            "source_name": "Adzuna",
        })
    return listings


def _fetch_adzuna(role: str, location: str | None, remote_only: bool, limit: int) -> list[dict] | None:
    if not (live_data._enabled() and settings.live_jobs_enabled):
        return None
    # Adzuna only runs job boards for some countries. If the person asked for a country it does
    # not cover (Pakistan, Thailand...), do not quietly search the US board instead.
    code = live_data._location_code(location or "") or _CITY_COUNTRY.get((location or "").strip().lower())
    if code and code not in live_data.ADZUNA_CURRENCY:
        return None
    key = f"jobs:{role.lower().strip()}:{(location or '').lower().strip()}:{int(remote_only)}:{limit}"
    listings = live_data._cached(key, JOBS_TTL, lambda: _adzuna_listings(role, location, remote_only, limit))
    if not listings:
        return None  # nothing returned / network hiccup / bad key -> fall back to the demo feed
    if remote_only:
        listings = [j for j in listings if j["remote"]]
    return listings


def _clean_html(text: str | None) -> str:
    """Plain text from a job description that arrives as HTML."""
    if not text:
        return ""
    plain = html.unescape(_TAG_RE.sub(" ", text))
    return _SPACE_RE.sub(" ", plain).strip()[:MAX_DESCRIPTION_CHARS]


def _mentions(text: str, term: str) -> bool:
    """Whole-word match, so \"us\" does not match \"austria\" or \"data\" \"database\"."""
    return re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", text) is not None


def _remotive_job(item: dict) -> dict:
    published = item.get("publication_date")
    return {
        "id": f"remotive-{item.get('id')}",
        "title": item.get("title") or "Untitled role",
        "company": item.get("company_name") or "Unknown company",
        "location": item.get("candidate_required_location") or "Worldwide",
        "remote": True,  # every Remotive listing is remote
        "salary_usd": None,  # Remotive's salary field is free text, so we do not guess a number
        "description": _clean_html(item.get("description")),
        "apply_url": item.get("url") or "#",
        "posted_days_ago": _days_ago(published),
        "posted_on": (published or "")[:10] or None,
        "source": "live",
        "source_name": "Remotive",
        "_tags": item.get("tags") or [],
    }


def _arbeitnow_job(item: dict) -> dict:
    created = item.get("created_at")
    if isinstance(created, (int, float)):  # the API sends a unix timestamp
        created = datetime.fromtimestamp(created, tz=timezone.utc).isoformat()
    created = str(created) if created else None
    return {
        "id": f"arbeitnow-{item.get('slug')}",
        "title": item.get("title") or "Untitled role",
        "company": item.get("company_name") or "Unknown company",
        "location": item.get("location") or "Unspecified",
        "remote": bool(item.get("remote")),
        "salary_usd": None,
        "description": _clean_html(item.get("description")),
        "apply_url": item.get("url") or "#",
        "posted_days_ago": _days_ago(created),
        "posted_on": (created or "")[:10] or None,
        "source": "live",
        "source_name": "Arbeitnow",
        "_tags": [*(item.get("tags") or []), *(item.get("job_types") or [])],
    }


def _remoteok_job(item: dict) -> dict:
    posted = item.get("date")
    if not posted and item.get("epoch"):
        try:
            posted = datetime.fromtimestamp(int(item["epoch"]), tz=timezone.utc).isoformat()
        except (TypeError, ValueError, OSError):
            posted = None
    try:
        salary = float(item.get("salary_min") or 0)
    except (TypeError, ValueError):
        salary = 0.0
    link = item.get("url") or item.get("apply_url") or ""
    if link.startswith("/"):
        link = f"https://remoteok.com{link}"
    return {
        "id": f"remoteok-{item.get('id')}",
        "title": item.get("position") or "Untitled role",
        "company": item.get("company") or "Unknown company",
        "location": item.get("location") or "Worldwide",
        "remote": True,  # every RemoteOK listing is remote
        "salary_usd": salary if salary > 0 else None,  # yearly USD; 0 means not disclosed
        "description": _clean_html(item.get("description")),
        "apply_url": link or "#",  # the posting on RemoteOK, as its terms require; its Apply button leads to the employer
        "posted_days_ago": _days_ago(posted),
        "posted_on": (posted or "")[:10] or None,
        "source": "live",
        "source_name": "RemoteOK",
        "_tags": item.get("tags") or [],
    }


def _get_json(url: str, params: dict | None = None) -> dict:
    resp = requests.get(url, params=params, headers=_HEADERS, timeout=8)
    resp.raise_for_status()
    return resp.json()


def _fetch_remotive() -> list[dict]:
    data = _get_json(REMOTIVE_URL)  # the whole current feed in one response
    jobs = [_remotive_job(i) for i in data.get("jobs", [])]
    if not jobs:
        raise ValueError("Remotive returned no jobs")
    return jobs


def _fetch_remoteok() -> list[dict]:
    data = _get_json(REMOTEOK_URL)
    if not isinstance(data, list):
        raise ValueError("RemoteOK returned an unexpected response")
    jobs = [_remoteok_job(i) for i in data if isinstance(i, dict) and i.get("position")]  # [0] is the legal notice
    if not jobs:
        raise ValueError("RemoteOK returned no jobs")
    return jobs


def _fetch_arbeitnow() -> list[dict]:
    jobs: list[dict] = []
    for page in range(1, ARBEITNOW_PAGES + 1):
        data = _get_json(ARBEITNOW_URL, {"page": page})
        jobs += [_arbeitnow_job(i) for i in data.get("data", [])]
    if not jobs:
        raise ValueError("Arbeitnow returned no jobs")
    return jobs


def _jobicy_job(item: dict) -> dict:
    published = str(item.get("pubDate")) if item.get("pubDate") else None
    industries = item.get("jobIndustry") or []
    kinds = item.get("jobType") or []
    tags = [*([industries] if isinstance(industries, str) else industries), *([kinds] if isinstance(kinds, str) else kinds)]
    try:
        low = float(item.get("salaryMin") or 0)
    except (TypeError, ValueError):
        low = 0.0
    yearly_usd = (
        str(item.get("salaryCurrency") or "").upper() == "USD"
        and str(item.get("salaryPeriod") or "").lower() in {"yearly", "year", "annual", "annually"}
    )
    geo = item.get("jobGeo") or "Worldwide"
    return {
        "id": f"jobicy-{item.get('id')}",
        "title": html.unescape(item.get("jobTitle") or "Untitled role"),
        "company": html.unescape(item.get("companyName") or "Unknown company"),
        "location": geo if isinstance(geo, str) else ", ".join(str(g) for g in geo),
        "remote": True,  # every Jobicy listing is remote
        "salary_usd": low if low > 0 and yearly_usd else None,  # other currencies/periods are not guessed into USD
        "description": _clean_html(item.get("jobDescription") or item.get("jobExcerpt")),
        "apply_url": item.get("url") or "#",
        "posted_days_ago": _days_ago(published),
        "posted_on": (published or "")[:10] or None,
        "source": "live",
        "source_name": "Jobicy",
        "_tags": tags,
    }


def _fetch_jobicy(role: str) -> list[dict]:
    data = _get_json(JOBICY_URL, {"count": 50, "tag": role})
    jobs = data.get("jobs") if isinstance(data, dict) else None
    if not isinstance(jobs, list):
        raise ValueError("Jobicy returned an unexpected response")
    return [_jobicy_job(i) for i in jobs if isinstance(i, dict) and i.get("jobTitle")]


def _filter_by_role(jobs: list[dict], role: str) -> list[dict]:
    """Keep listings that actually mention every word of the role, best matches first
    (all words in the title > in title or tags > anywhere), newest first within a tier."""
    tokens = [t for t in re.findall(r"[a-z0-9+#.]+", role.lower()) if len(t) >= 2 and t not in _IGNORED_ROLE_WORDS]
    if not tokens:
        return []
    ranked = []
    for job in jobs:
        title = job["title"].lower()
        with_tags = f"{title} {' '.join(str(t).lower() for t in job.get('_tags', []))}"
        everything = f"{with_tags} {job['description'].lower()}"
        if all(_mentions(title, t) for t in tokens):
            tier = 3
        elif all(_mentions(with_tags, t) for t in tokens):
            tier = 2
        elif all(_mentions(everything, t) for t in tokens):
            tier = 1
        else:
            continue
        ranked.append((tier, job))
    ranked.sort(key=lambda pair: (-pair[0], pair[1]["posted_days_ago"]))
    return [{k: v for k, v in job.items() if k != "_tags"} for _, job in ranked]


def _filter_by_location(jobs: list[dict], location: str | None) -> list[dict]:
    where = (location or "").strip().lower()
    if not where or where in {"global", "worldwide", "anywhere", "remote"}:
        return jobs
    wanted = (where, *_LOCATION_ALIASES.get(where, ()))
    kept = []
    for job in jobs:
        place = job["location"].lower()
        # Worldwide-remote listings are open to applicants from anywhere.
        if any(_mentions(place, w) for w in (*wanted, "worldwide", "anywhere")):
            kept.append(job)
    return kept


_GENERIC_PLACES = {"", "any", "global", "worldwide", "anywhere", "remote"}
# Which country a well-known city is in, so "London" finds UK job boards instead of nothing.
_CITY_COUNTRY = {
    "london": "GB", "manchester": "GB", "birmingham": "GB", "leeds": "GB", "glasgow": "GB", "edinburgh": "GB",
    "lahore": "PK", "karachi": "PK", "islamabad": "PK", "rawalpindi": "PK", "peshawar": "PK",
    "faisalabad": "PK", "multan": "PK", "quetta": "PK", "sialkot": "PK",
    "mumbai": "IN", "delhi": "IN", "bangalore": "IN", "bengaluru": "IN", "pune": "IN",
    "dubai": "AE", "abu dhabi": "AE",
    "new york": "US", "san francisco": "US", "seattle": "US", "austin": "US", "chicago": "US",
    "toronto": "CA", "vancouver": "CA", "sydney": "AU", "melbourne": "AU",
    "berlin": "DE", "munich": "DE",
}
# Indeed runs a separate site per country; only the ones we are sure about.
_INDEED_DOMAINS = {
    "PK": "pk.indeed.com", "IN": "in.indeed.com", "GB": "uk.indeed.com", "US": "www.indeed.com",
    "CA": "ca.indeed.com", "AU": "au.indeed.com", "DE": "de.indeed.com", "AE": "ae.indeed.com", "SG": "sg.indeed.com",
}


def _is_place(location: str | None) -> bool:
    """True when the person asked for an actual place (not blank / Remote / Worldwide)."""
    return (location or "").strip().lower() not in _GENERIC_PLACES


def _board_links(role: str, location: str | None) -> list[dict]:
    """Search pages on big job boards for this role + place. They are plain links the person
    opens themselves; we do not scrape those sites."""
    place = (location or "").strip()
    code = live_data._location_code(place)
    is_country = bool(code)
    code = code or _CITY_COUNTRY.get(place.lower())
    q = quote(role)
    links = [{"name": "LinkedIn Jobs", "url": f"https://www.linkedin.com/jobs/search/?keywords={q}&location={quote(place)}"}]
    domain = _INDEED_DOMAINS.get(code or "")
    if domain:
        where = "" if is_country else f"&l={quote(place)}"
        links.append({"name": "Indeed", "url": f"https://{domain}/jobs?q={q}{where}"})
    if code == "PK":
        links.append({"name": "Rozee.pk", "url": f"https://www.rozee.pk/job/jsearch/q/{q}"})
    return links


def _dedupe(jobs: list[dict]) -> list[dict]:
    """The same vacancy is often posted on several boards; keep the first (best-ranked) copy."""
    seen: set[tuple[str, str]] = set()
    unique = []
    for job in jobs:
        key = (job["title"].strip().lower(), job["company"].strip().lower())
        if key not in seen:
            seen.add(key)
            unique.append(job)
    return unique


def _fetch_open_feeds(role: str, location: str | None, remote_only: bool, limit: int) -> list[dict] | None:
    """Real listings from Remotive + RemoteOK + Arbeitnow.

    None  = feeds off or unreachable (or, when no place was asked for, nothing relevant), so the
            caller can fall back to the demo feed.
    []    = the feeds are working but have nothing real in the place the person asked for. We never
            invent jobs for a place: the caller tells the person and points to local job boards."""
    if not (live_data._enabled() and settings.OPEN_JOB_FEEDS_ENABLED):
        return None
    pool: list[dict] = []
    for key, fetch in (
        ("feed:remotive", _fetch_remotive),
        ("feed:remoteok", _fetch_remoteok),
        ("feed:arbeitnow", _fetch_arbeitnow),
    ):
        pool += live_data._cached(key, OPEN_FEEDS_TTL, fetch) or []
    if not pool:
        return None
    jobs = _dedupe(_filter_by_location(_filter_by_role(pool, role), location))
    if remote_only:
        jobs = [j for j in jobs if j["remote"]]
    if jobs:
        return jobs[: max(limit * 2, 24)]
    return [] if _is_place(location) else None


def _open_pool() -> list[dict]:
    """All current listings from the open job feeds (empty when they are off or unreachable)."""
    if not (live_data._enabled() and settings.OPEN_JOB_FEEDS_ENABLED):
        return []
    pool: list[dict] = []
    for key, fetch in (
        ("feed:remotive", _fetch_remotive),
        ("feed:remoteok", _fetch_remoteok),
        ("feed:arbeitnow", _fetch_arbeitnow),
    ):
        pool += live_data._cached(key, OPEN_FEEDS_TTL, fetch) or []
    return pool


def live_top_companies(role: str, location: str | None = None, limit: int = 5) -> list[dict] | None:
    """Real companies that have open vacancies for this role right now, taken from the live job
    feeds, most openings first. Each row links to the company's newest real posting.
    None when the feeds are off/unreachable or nothing matches, so the caller can say so."""
    pool = _open_pool()
    if not pool:
        return None
    jobs = _dedupe(_filter_by_location(_filter_by_role(pool, role), location if _is_place(location) else None))
    if not jobs:
        return None
    by_company: dict[str, list[dict]] = {}
    for job in jobs:
        by_company.setdefault(job["company"].strip(), []).append(job)
    rows = []
    for company, company_jobs in by_company.items():
        company_jobs.sort(key=lambda j: j["posted_days_ago"])  # newest first
        newest = company_jobs[0]
        rows.append({
            "company": company,
            "open_roles": len(company_jobs),
            "newest_posted_days_ago": newest["posted_days_ago"],
            "newest_title": newest["title"],
            "location": newest["location"],
            "apply_url": newest["apply_url"],
            "source_name": newest.get("source_name"),
        })
    rows.sort(key=lambda r: (-r["open_roles"], r["newest_posted_days_ago"], r["company"].lower()))
    return rows[:limit]


def live_role_skills(role: str, top_n: int = 12) -> dict | None:
    """What real vacancies for this role ask for right now: the skills named most often across
    the live listings from the open job feeds. Returns None when the feeds are off or
    unreachable, or when fewer than 5 listings match the role (too few to say anything honest)."""
    if not (live_data._enabled() and settings.OPEN_JOB_FEEDS_ENABLED):
        return None
    pool: list[dict] = []
    for key, fetch in (
        ("feed:remotive", _fetch_remotive),
        ("feed:remoteok", _fetch_remoteok),
        ("feed:arbeitnow", _fetch_arbeitnow),
    ):
        pool += live_data._cached(key, OPEN_FEEDS_TTL, fetch) or []
    jobs = _dedupe(_filter_by_role(pool, role))
    if len(jobs) < 5:
        return None
    counts: dict[str, int] = {}
    for job in jobs:
        for skill in extract_skills(f"{job['title']} {job['description']}"):
            counts[skill] = counts.get(skill, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    skills = [
        {"skill": s, "jobs": c, "pct": round(100 * c / len(jobs))}
        for s, c in ranked[:top_n]
        if c >= 2  # a skill named by a single listing is noise
    ]
    if not skills:
        return None
    return {
        "based_on_jobs": len(jobs),
        "skills": skills,
        "sources": sorted({j["source_name"] for j in jobs if j.get("source_name")}),
    }


def real_vacancies(role: str, location: str | None = None, limit: int = 8) -> dict:
    """Open vacancies for a role from real job boards only, for the Career Copilot page.

    Never returns sample jobs. When the free boards have nothing for the role (they mostly list
    remote, tech and business jobs, so nurses, teachers or civil engineers often get none), the
    result says so plainly and carries search links to the big job boards instead."""
    place = (location or "").strip()
    jobs: list[dict] = []
    jobs += _fetch_adzuna(role, place or None, False, limit) or []
    if live_data._enabled() and settings.OPEN_JOB_FEEDS_ENABLED:
        pool = _open_pool()
        pool += live_data._cached(f"feed:jobicy:{role.lower().strip()}", JOBICY_TTL, lambda: _fetch_jobicy(role)) or []
        found = _filter_by_role(pool, role)
        jobs += _filter_by_location(found, place) if _is_place(place) else found
    jobs = _dedupe([j for j in jobs if j.get("apply_url") and j["apply_url"] != "#"])[:limit]  # every row must open a real posting

    q = quote(role)
    links = (
        _board_links(role, place) if _is_place(place)
        else [{"name": "LinkedIn Jobs", "url": f"https://www.linkedin.com/jobs/search/?keywords={q}"}]
    )
    google_query = f"{role} jobs" + (f" in {place}" if place else "")
    links.append({"name": "Google Jobs", "url": f"https://www.google.com/search?q={quote(google_query)}&ibp=htl;jobs"})

    notice = None
    if not jobs:
        notice = (
            f"No open {role} vacancies were found on the free job boards right now"
            + (f" for {place}" if place else "")
            + ". They mostly list remote, tech and business roles, so use the job-board links below to search the full market."
        )
    elif _is_place(place) and not any(_mentions(j["location"].lower(), place.lower()) for j in jobs):
        notice = f"These are remote roles open to applicants from {place}. For on-site jobs there, use the job-board links below."

    return {
        "role": role,
        "jobs": jobs,
        "sources": sorted({j["source_name"] for j in jobs if j.get("source_name")}),
        "notice": notice,
        "board_links": links,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def find_matching_jobs(resume_text: str, target_role: str, target_location: str | None,
                        remote_only: bool, max_results: int) -> dict:
    live = _fetch_adzuna(target_role, target_location, remote_only, max_results)
    if live is None:
        live = _fetch_open_feeds(target_role, target_location, remote_only, max_results)
    # Sample listings exist only when DEMO_DATA_ENABLED is on (offline demos, tests). Otherwise, with
    # no real vacancies we return nothing and say so, rather than inventing jobs.
    if live is not None:
        listings = live
    elif settings.DEMO_DATA_ENABLED:
        listings = job_seed_listings(target_role, target_location, remote_only, limit=max(max_results * 2, 24))
    else:
        listings = []

    scored = []
    for job in listings:
        gap = analyze_gap(resume_text, job["description"])
        job_with_score = {**job, "match_score_pct": gap["match_score_pct"]}
        scored.append(job_with_score)

    scored.sort(key=lambda j: j["match_score_pct"], reverse=True)
    top = scored[:max_results]

    # Be upfront when a place was asked for: say what we found, and point to local job boards.
    notice = None
    board_links: list[dict] = []
    if _is_place(target_location):
        place = target_location.strip()
        board_links = _board_links(target_role, place)
        open_feeds_only = bool(top) and all(j.get("source_name") in ("Remotive", "RemoteOK", "Arbeitnow") for j in top)
        if live is None and top:
            notice = "The live job boards could not be reached, so these are sample listings, not real jobs."
        elif live is None:
            notice = (
                f"No real {target_role} vacancies could be shown for {place}: the live job boards could not be "
                f"reached or had nothing relevant. Try the job boards below."
            )
        elif not top:
            notice = (
                f"No live {target_role} jobs in {place} were found on the free job boards (Remotive, RemoteOK and "
                f"Arbeitnow mostly list remote and European roles). Try the local job boards below."
            )
        elif open_feeds_only and not any(_mentions(j["location"].lower(), place.lower()) for j in top):
            notice = (
                f"These are remote roles open to applicants from {place}. No on-site {place} jobs were found "
                f"on the free job boards, so try the local job boards below for those."
            )
    elif not top:
        # No place asked for and nothing real found: say so, and point to the real job boards.
        notice = (
            f"No live {target_role} vacancies were found on the free job boards right now (they mostly list remote, "
            f"tech and business roles). Use the real job boards below to search the full market."
        )
        board_links = [
            {"name": "LinkedIn Jobs", "url": f"https://www.linkedin.com/jobs/search/?keywords={quote(target_role)}"},
            {"name": "Google Jobs", "url": f"https://www.google.com/search?q={quote(target_role + ' jobs')}&ibp=htl;jobs"},
        ]

    return {
        "query_role": target_role,
        "total_considered": len(listings),
        "jobs": top,
        "data_source": "live" if live is not None else ("demo" if settings.DEMO_DATA_ENABLED else "none"),
        "sources": sorted({j["source_name"] for j in top if j.get("source_name")}),
        "notice": notice,
        "board_links": board_links,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
