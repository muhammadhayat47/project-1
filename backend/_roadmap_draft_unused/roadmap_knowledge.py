"""Curated career-roadmap knowledge base: combines the per-field data files and finds the
right roadmap for any job title a person types (exact title, alias, or a close match)."""
from __future__ import annotations

import difflib
import re

from app.services.roadmap_data_business import BUSINESS_ROADMAPS
from app.services.roadmap_data_other import OTHER_ROADMAPS
from app.services.roadmap_data_tech import TECH_ROADMAPS

ROADMAPS: dict[str, dict] = {**TECH_ROADMAPS, **BUSINESS_ROADMAPS, **OTHER_ROADMAPS}

# Words that describe seniority, not the kind of work, so "Senior Data Analyst" finds "data analyst".
_SENIORITY = re.compile(
    r"\b(senior|junior|jr|sr|lead|principal|staff|head of|associate|entry level|entry-level|intern|trainee|fresher|"
    r"assistant|i|ii|iii)\b"
)
# Words too generic to identify a field on their own ("engineer", "manager"...).
_GENERIC = {
    "engineer", "developer", "manager", "specialist", "analyst", "officer", "executive", "assistant",
    "technician", "consultant", "administrator", "coordinator", "designer", "writer", "of", "and", "the", "a",
}


def _norm(text: str) -> str:
    t = (text or "").lower().replace("&", " and ")
    t = re.sub(r"[^a-z0-9+#/. ]", " ", t)
    t = _SENIORITY.sub(" ", t)
    return re.sub(r"\s+", " ", t).strip()


def _build_index() -> dict[str, str]:
    index: dict[str, str] = {}
    for key, entry in ROADMAPS.items():
        index[_norm(key)] = key
        for alias in entry["aliases"]:
            index.setdefault(_norm(alias), key)
    return index


_INDEX = _build_index()


def find_roadmap(target_role: str) -> tuple[str, dict] | None:
    """Return (roadmap key, entry) for a job title, or None if we have no curated roadmap for it."""
    t = _norm(target_role)
    if not t:
        return None

    # 1. exact title or alias
    if t in _INDEX:
        key = _INDEX[t]
        return key, ROADMAPS[key]

    # 2. a known title appears inside what was typed ("remote python backend developer")
    contained = [n for n in _INDEX if len(n) >= 4 and re.search(rf"(?<![a-z0-9]){re.escape(n)}(?![a-z0-9])", t)]
    if contained:
        key = _INDEX[max(contained, key=len)]
        return key, ROADMAPS[key]

    # 3. close spelling ("data analyts", "cyber security analist")
    close = difflib.get_close_matches(t, list(_INDEX), n=1, cutoff=0.82)
    if close:
        key = _INDEX[close[0]]
        return key, ROADMAPS[key]

    # 4. the distinctive words overlap ("sales analyst" -> sales, "react frontend" -> frontend)
    words = {w for w in re.findall(r"[a-z0-9+#.]+", t) if w not in _GENERIC and len(w) > 2}
    if words:
        best_key, best_score = None, 0
        for name, key in _INDEX.items():
            score = len(words & {w for w in re.findall(r"[a-z0-9+#.]+", name) if w not in _GENERIC})
            if score > best_score:
                best_key, best_score = key, score
        if best_key and best_score >= 1:
            return best_key, ROADMAPS[best_key]
    return None


def all_titles() -> list[str]:
    """Every curated roadmap title (used for suggestions and tests)."""
    return sorted(ROADMAPS)
