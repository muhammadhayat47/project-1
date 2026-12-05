"""Records real job postings in the database and builds hiring history from them.

Why: the free job boards only show jobs that are open right now, so there is no free source
of last year's hiring numbers. Instead we write down every real posting we see (once), and
count them by the week they were posted. The history is therefore real, and it grows every
day the app is used, even after a board removes a listing.

Caveat built into the numbers: a board's current feed only contains postings that are still
open. When we first start recording, only the last BACKFILL_DAYS days of that feed are trusted
(older postings that already expired are missing, which would make the past look too quiet).
"""
from __future__ import annotations

import logging
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.db_models import JobPosting

log = logging.getLogger(__name__)

BACKFILL_DAYS = 28  # how far back a board's current listings are trusted when recording starts
MIN_WEEKS = 4  # full weeks of history needed before a chart/forecast is shown
MIN_POSTINGS = 10  # matching postings needed in that history
# Below those, but with at least this much real data, the real weekly counts are still drawn
# (without a forecast) instead of an empty page.
EARLY_MIN_WEEKS = 2
EARLY_MIN_POSTINGS = 3
SUGGEST_WEEKS = 8  # how far back to look when suggesting roles that already have data
MAX_WEEKS = 52


def today_utc() -> date:
    return datetime.now(timezone.utc).date()


def _monday(d: date) -> date:
    return d - timedelta(days=d.weekday())


def week_label(monday: date) -> str:
    iso = monday.isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def _parse_date(text: str | None) -> date | None:
    try:
        return date.fromisoformat(text[:10]) if text else None
    except ValueError:
        return None


def record_postings(db: Session, jobs: list[dict] | None) -> int:
    """Store real postings we have not seen before. Returns how many were new.

    Never raises: recording is a bonus and must not break the page that triggered it."""
    fresh: dict[tuple[str, str], dict] = {}
    for job in jobs or []:
        source, ext_id, title = job.get("source_name"), job.get("id"), job.get("title")
        if source and ext_id and title and job.get("source") != "demo":
            fresh[(source, str(ext_id))] = job
    if not fresh:
        return 0
    try:
        sources = {source for source, _ in fresh}
        known = {
            (row[0], row[1])
            for row in db.query(JobPosting.source_name, JobPosting.external_id).filter(JobPosting.source_name.in_(sources)).all()
        }
        today = today_utc()
        added = 0
        for key, job in fresh.items():
            if key in known:
                continue
            posted = _parse_date(job.get("posted_on"))
            if posted and posted > today:
                posted = today
            tags = " ".join(str(t) for t in job.get("_tags") or [])
            text = f"{job['title']} {tags} {(job.get('description') or '')[:1500]}".lower()
            db.add(JobPosting(
                source_name=key[0],
                external_id=key[1],
                title=job["title"][:300],
                company=(job.get("company") or "")[:200],
                location=(job.get("location") or "")[:200],
                remote=bool(job.get("remote")),
                apply_url=(job.get("apply_url") or "")[:600],
                search_text=text,
                posted_on=posted,
                listed_on=posted or today,
            ))
            added += 1
        if added:
            db.commit()
        return added
    except Exception:  # noqa: BLE001 - e.g. two requests recording the same posting at once
        db.rollback()
        log.warning("Could not record job postings", exc_info=True)
        return 0


def suggest_roles(db: Session, titles: list[str], today: date | None = None, limit: int = 6) -> list[dict]:
    """Job titles (from `titles`) that already have the most real recorded postings, so the person
    can jump to a role where a chart is available: [{"role": ..., "postings": n}, ...]."""
    from app.services import job_service  # local import, see weekly_history

    today = today or today_utc()
    start = _monday(today) - timedelta(weeks=SUGGEST_WEEKS)
    rows = db.query(JobPosting).filter(JobPosting.listed_on >= start).all()
    items = [
        {
            "id": r.id,
            "title": r.title,
            "company": r.company or "",
            "location": r.location or "",
            "description": r.search_text or "",
            "_tags": [],
            "posted_days_ago": max(0, (today - r.listed_on).days),
        }
        for r in rows
    ]
    if not items:
        return []
    ranked = []
    for title in titles:
        n = len(job_service._dedupe(job_service._filter_by_role(items, title)))
        if n >= EARLY_MIN_POSTINGS:
            ranked.append({"role": title, "postings": n})
    ranked.sort(key=lambda r: (-r["postings"], r["role"]))
    return ranked[:limit]


def weekly_history(db: Session, role: str, location: str | None, today: date | None = None) -> dict:
    """Real postings for a role, counted per full week (Monday to Sunday), oldest first.

    Returns {"weeks": [(monday, count), ...], "total", "recording_since", "stored"}.
    The current, unfinished week is left out so it cannot look like a sudden drop."""
    from app.services import job_service  # local import: job_service does not know about the database

    today = today or today_utc()
    this_monday = _monday(today)
    stored = db.query(func.count(JobPosting.id)).scalar() or 0
    first_seen = db.query(func.min(JobPosting.first_seen)).scalar()
    recording_since = first_seen.date() if first_seen else None
    result = {"weeks": [], "total": 0, "recording_since": recording_since, "stored": stored}
    if recording_since is None:
        return result

    start = max(_monday(recording_since - timedelta(days=BACKFILL_DAYS)), this_monday - timedelta(weeks=MAX_WEEKS))
    rows = (
        db.query(JobPosting)
        .filter(JobPosting.listed_on >= start, JobPosting.listed_on < this_monday)
        .all()
    )
    items = [
        {
            "id": r.id,
            "title": r.title,
            "company": r.company or "",
            "location": r.location or "",
            "description": r.search_text or "",
            "_tags": [],
            "posted_days_ago": max(0, (today - r.listed_on).days),
            "listed_on": r.listed_on,
        }
        for r in rows
    ]
    matched = job_service._filter_by_role(items, role)
    if job_service._is_place(location):
        matched = job_service._filter_by_location(matched, location)

    counts: dict[date, int] = {}
    seen: set[tuple[date, str, str]] = set()
    for job in matched:
        week = _monday(job["listed_on"])
        key = (week, job["title"].strip().lower(), job["company"].strip().lower())
        if key in seen:  # the same vacancy posted on two boards counts once that week
            continue
        seen.add(key)
        counts[week] = counts.get(week, 0) + 1

    weeks: list[tuple[date, int]] = []
    cursor = start
    while cursor < this_monday:
        weeks.append((cursor, counts.get(cursor, 0)))
        cursor += timedelta(weeks=1)
    result["weeks"] = weeks
    result["total"] = sum(count for _, count in weeks)
    return result
