"""Shared helpers for the curated career-roadmap knowledge base.

Every roadmap in roadmap_data_*.py is written by hand from well-known, real learning
resources, certifications and licensing bodies, so the Career Copilot gives a plan a
person can actually follow, instead of generic placeholder tasks.

Entry format (see `role()`):
    field            broad area, shown in the UI ("Data & AI", "Healthcare"...)
    aliases          other job titles that should map to this roadmap
    overview         2-3 honest sentences on what the job is and how people get in
    hours            (low, high) rough hours of study + practice to become job-ready from a
                     beginner's start, or None when the path is a multi-year qualification
    stages           ordered learning stages (see `S()`); stages whose skills the person
                     already has are shortened to a quick review
    projects         portfolio / practical-experience ideas
    certifications   real certifications / qualifications (and whether they are needed)
    interview        role-specific interview and job-search preparation tasks
    reality_check    optional blunt note (licensing, entry route, common pitfalls)
    regulated        True for licensed professions where courses alone are not enough
"""
from __future__ import annotations


def S(focus: str, tasks: list[str], resources: list[str], milestone: str, skills: tuple[str, ...] = ()) -> dict:
    """One learning stage. `skills` are lowercase skill tags used to detect what the person
    already knows (matched against their 'skills you already have' list)."""
    return {
        "focus": focus,
        "tasks": tasks,
        "resources": resources,
        "milestone": milestone,
        "skills": [s.lower() for s in skills],
    }


def role(
    field: str,
    overview: str,
    stages: list[dict],
    projects: list[str],
    certifications: list[str],
    interview: list[str],
    aliases: tuple[str, ...] = (),
    hours: tuple[int, int] | None = None,
    reality_check: str | None = None,
    regulated: bool = False,
) -> dict:
    return {
        "field": field,
        "aliases": [a.lower() for a in aliases],
        "overview": overview,
        "stages": stages,
        "projects": projects,
        "certifications": certifications,
        "interview": interview,
        "hours": hours,
        "reality_check": reality_check,
        "regulated": regulated,
    }
