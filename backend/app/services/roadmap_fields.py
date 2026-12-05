"""Helper that defines one curated, field-specific 90-day roadmap.

Each field describes the real learning path for a profession: what to learn first,
which tools and courses are standard, what to build, and what hiring managers ask.
roadmap_service.py turns a field into 7 week-blocks personalised to the user.
"""
from __future__ import annotations


def field(
    key: str,
    label: str,
    roles: list[str],
    skills: list[str],
    found: list[str],
    c1: tuple[str, list[str]],
    c2: tuple[str, list[str]],
    project: str,
    capstone: str,
    interview: list[str],
    creds: list[str],
) -> dict:
    """roles: lowercase job titles this roadmap serves. skills: the core skills used to
    work out the user's gap. found/c1/c2/project/capstone/interview feed the 7 blocks;
    creds are real courses, certificates and practice sites shown as resources."""
    return {
        "key": key,
        "label": label,
        "roles": [r.lower() for r in roles],
        "skills": skills,
        "found": found,
        "c1": c1,
        "c2": c2,
        "project": project,
        "capstone": capstone,
        "interview": interview,
        "creds": creds,
    }
