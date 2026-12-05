"""
AI Career Copilot module — generates a personalized 90-day learning roadmap.

Tries GPT-4o first (if OPENAI_API_KEY is set) for a nuanced, freeform plan.
Otherwise falls back to a deterministic template generator built from a
curated role -> core-skills map, which still personalizes on the skills the
user already has, so the fallback is a genuinely useful roadmap, not a
placeholder.
"""
from __future__ import annotations

import json
import re

from app.services import ai_client
from app.services import roadmap_fields_business, roadmap_fields_other, roadmap_fields_tech

# Curated, field-specific roadmaps (real courses, tools, projects, credentials).
ALL_FIELDS: list[dict] = [
    *roadmap_fields_tech.FIELDS,
    *roadmap_fields_business.FIELDS,
    *roadmap_fields_other.FIELDS,
]
_ROLE_TO_FIELD: dict[str, dict] = {role: f for f in ALL_FIELDS for role in f["roles"]}
# Words that say nothing about the field (seniority, generic job nouns).
_GENERIC_WORDS = {
    "engineer", "developer", "manager", "analyst", "specialist", "executive", "officer", "senior", "junior",
    "lead", "principal", "staff", "intern", "associate", "assistant", "head", "director", "of", "and", "the", "for", "a", "an",
}

ROLE_SKILL_MAP: dict[str, list[str]] = {
    "software engineer": ["git", "python", "sql", "rest api", "docker", "ci/cd", "problem solving"],
    "frontend developer": ["html", "css", "javascript", "react", "typescript", "git", "figma"],
    "backend developer": ["python", "sql", "rest api", "docker", "postgresql", "fastapi", "git"],
    "full stack developer": ["javascript", "react", "node.js", "sql", "rest api", "git", "docker"],
    "data scientist": ["python", "pandas", "numpy", "statistics", "machine learning", "sql", "data visualization"],
    "data analyst": ["sql", "excel", "power bi", "data analysis", "statistics", "data visualization"],
    "machine learning engineer": ["python", "machine learning", "deep learning", "pytorch", "docker", "sql", "statistics"],
    "ai engineer": ["python", "llm", "prompt engineering", "machine learning", "rest api", "docker"],
    "devops engineer": ["docker", "kubernetes", "ci/cd", "aws", "terraform", "git", "python"],
    "cloud engineer": ["aws", "azure", "gcp", "terraform", "docker", "kubernetes", "ci/cd"],
    "product manager": ["project management", "agile", "stakeholder management", "data analysis", "communication", "user research"],
    "project manager": ["project management", "agile", "scrum", "stakeholder management", "communication", "excel"],
    "ui/ux designer": ["figma", "ui/ux design", "wireframing", "user research", "adobe xd", "communication"],
    "qa engineer": ["sql", "git", "rest api", "problem solving", "agile", "python"],
    "business analyst": ["sql", "excel", "data analysis", "stakeholder management", "communication", "power bi"],
    "digital marketing specialist": ["seo", "content marketing", "google analytics", "communication", "data analysis"],
    "financial analyst": ["excel", "financial modeling", "statistics", "data analysis", "communication"],
    "hr generalist": ["communication", "stakeholder management", "excel", "leadership", "negotiation"],
    "cybersecurity analyst": ["sql", "git", "docker", "problem solving", "aws", "python"],
    "data engineer": ["python", "sql", "airflow", "spark", "docker", "aws", "kafka"],
}

GENERIC_SKILLS = ["communication", "problem solving", "project management", "excel", "data analysis", "critical thinking"]

WEEK_PHASES = [
    ("Week 1-2", "Foundations & role clarity"),
    ("Week 3-4", "Core skill building I"),
    ("Week 5-6", "Core skill building II"),
    ("Week 7-8", "Applied mini-project"),
    ("Week 9-10", "Portfolio & real-world practice"),
    ("Week 11", "Interview & networking prep"),
    ("Week 12-13", "Job-ready polish & applications"),
]


def _required_skills_for(target_role: str) -> list[str]:
    key = target_role.lower().strip()
    if key in ROLE_SKILL_MAP:
        return ROLE_SKILL_MAP[key]
    for k, v in ROLE_SKILL_MAP.items():
        if k in key or key in k:
            return v
    tokens = re.findall(r"[a-z]+", key)
    for k, v in ROLE_SKILL_MAP.items():
        if any(tok in k for tok in tokens):
            return v
    return GENERIC_SKILLS


def _generic_roadmap(current_role: str | None, target_role: str, known_skills: list[str], weekly_hours: int) -> dict:
    required = _required_skills_for(target_role)
    known_l = {s.lower() for s in known_skills}
    gap_skills = [s for s in required if s.lower() not in known_l] or required[:4]

    weeks = []
    skills_per_phase = max(1, round(len(gap_skills) / max(1, len(WEEK_PHASES) - 2)))
    idx = 0
    for i, (label, focus) in enumerate(WEEK_PHASES):
        if i == 0:
            tasks = [
                f"Map the {target_role} role: responsibilities, tools, and 5 target companies",
                f"Audit current skills against {target_role} requirements and set a weekly {weekly_hours}h study block",
                "Set up a public portfolio (GitHub / personal site) if you don't have one",
            ]
            milestone = "Clear gap list + study schedule locked in"
        elif i in (1, 2):
            chunk = gap_skills[idx: idx + skills_per_phase] or gap_skills[-1:]
            idx += skills_per_phase
            tasks = [f"Complete a focused course or project on: {s}" for s in chunk]
            tasks.append(f"Practice with {weekly_hours // 2}h of hands-on exercises this week")
            milestone = f"Working knowledge of {', '.join(chunk) if chunk else 'core skills'}"
        elif i == 3:
            tasks = [
                f"Build one applied project that uses {', '.join(gap_skills[:3]) if gap_skills else 'your core skills'}",
                "Document the project (README, screenshots, short write-up)",
            ]
            milestone = "First portfolio-ready project shipped"
        elif i == 4:
            tasks = [
                "Build a second, more ambitious project or contribute to an open-source repo",
                "Get feedback from a mentor, peer, or online community",
            ]
            milestone = "Two strong portfolio pieces + feedback incorporated"
        elif i == 5:
            tasks = [
                f"Rewrite your resume and LinkedIn around {target_role}",
                "Prepare 5 STAR-format stories from your projects and past experience",
                "Reach out to 10 people in your target companies for informational chats",
            ]
            milestone = "Interview-ready resume + STAR stories + warm network"
        else:
            tasks = [
                "Mock interview practice (technical + behavioral)",
                f"Apply to a focused list of {target_role} roles using the Auto-Apply module",
                "Iterate resume/portfolio based on interview feedback",
            ]
            milestone = "Actively interviewing with a tightened application pipeline"
        weeks.append({"week_range": label, "focus": focus, "tasks": tasks, "milestone": milestone})

    summary = (
        f"A {weekly_hours}h/week plan to move from "
        f"{current_role or 'your current background'} to {target_role} in about 90 days, "
        f"closing the gap on: {', '.join(gap_skills[:5]) if gap_skills else 'role-specific polish'}."
    )
    return {"target_role": target_role, "source": "template", "summary": summary, "weeks": weeks, "field": None, "resources": []}


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9+#/ ]", " ", text.lower())).strip()


def _stem(word: str) -> str:
    return word[:-1] if len(word) > 3 and word.endswith("s") else word


def find_field(target_role: str) -> tuple[dict | None, bool]:
    """The curated field roadmap for a role, and whether the match is exact.

    Exact: the role is listed, or contains a listed role ("Senior Data Scientist").
    Otherwise the field sharing the most distinctive words ("Cloud Developer" ->
    cloud) is used and the caller says so. (None, False) means no field fits."""
    target = _normalise(target_role)
    if not target:
        return None, False
    if target in _ROLE_TO_FIELD:
        return _ROLE_TO_FIELD[target], True
    contained = [r for r in _ROLE_TO_FIELD if re.search(rf"(?<![a-z0-9]){re.escape(r)}(?![a-z0-9])", target)]
    if contained:
        return _ROLE_TO_FIELD[max(contained, key=len)], True

    words = {_stem(w) for w in target.split() if w not in _GENERIC_WORDS and len(w) >= 3}
    best, best_score = None, 0
    for f in ALL_FIELDS:
        vocabulary = {_stem(w) for text in [f["label"], *f["roles"]] for w in _normalise(text).split()}
        score = len(words & vocabulary)
        if score > best_score:
            best, best_score = f, score
    return (best, False) if best else (None, False)


def _field_roadmap(fld: dict, current_role: str | None, target_role: str, known_skills: list[str],
                   weekly_hours: int, exact: bool) -> dict:
    known = {s.lower().strip() for s in known_skills}
    have = [s for s in fld["skills"] if s.lower() in known]
    gap = [s for s in fld["skills"] if s.lower() not in known]
    practice_hours = max(1, weekly_hours // 2)

    if have:
        audit = (f"You already list {', '.join(have)}: move quickly through those topics and spend the time you save "
                 f"on the gaps ({', '.join(gap) if gap else 'projects and interview practice'})")
    else:
        audit = "Skim every stage of this plan and mark which topics are new to you; start with those"
    focus1, tasks1 = fld["c1"]
    focus2, tasks2 = fld["c2"]

    weeks = [
        {"week_range": "Week 1-2", "focus": "Foundations & role clarity",
         "tasks": [*fld["found"], audit,
                   f"Block {weekly_hours}h a week in your calendar (about {weekly_hours * 13}h over 13 weeks)"],
         "milestone": "Gap list and study schedule locked in"},
        {"week_range": "Week 3-4", "focus": focus1,
         "tasks": [*tasks1, f"Spend about {practice_hours}h of each week's {weekly_hours}h on hands-on practice, not just reading or watching"],
         "milestone": f"{focus1}: you can explain and use it without notes"},
        {"week_range": "Week 5-6", "focus": focus2,
         "tasks": [*tasks2, "Write a short note each week on what you learned and what still confuses you"],
         "milestone": f"{focus2}: you can explain and use it without notes"},
        {"week_range": "Week 7-8", "focus": "Applied mini-project",
         "tasks": [fld["project"], "Write it up (README or case study with screenshots or results) so you can show it to employers"],
         "milestone": "First portfolio-ready project shipped and written up"},
        {"week_range": "Week 9-10", "focus": "Portfolio & real-world practice",
         "tasks": [fld["capstone"], "Share your work with a mentor, teacher or an online community in your field and improve it from their feedback"],
         "milestone": "Second strong portfolio piece with feedback applied"},
        {"week_range": "Week 11", "focus": "Interview & networking prep",
         "tasks": [*fld["interview"],
                   f"Rewrite your resume and LinkedIn around {target_role}, using your projects as evidence",
                   "Prepare 5 STAR-format stories and contact 10 people in your target field for short informational chats"],
         "milestone": "Interview-ready resume, STAR stories and practised answers"},
        {"week_range": "Week 12-13", "focus": "Job-ready polish & applications",
         "tasks": [f"Choose which credential or resource to invest in next: {'; '.join(fld['creds'])}",
                   f"Apply to a focused list of {target_role} roles using the Auto-Apply module, tailoring each application",
                   "Do mock interviews and improve your resume and portfolio from the feedback"],
         "milestone": "Actively applying and interviewing with a tightened pipeline"},
    ]

    summary = (
        f"A {weekly_hours}h/week plan to move from {current_role or 'your current background'} to {target_role} in about 90 days, "
        f"following the standard learning path for {fld['label'].lower()}. "
        + (f"Skills still to build: {', '.join(gap[:5])}." if gap else "You already list the core skills, so the plan focuses on projects and interviews.")
    )
    if not exact:
        summary += f" We did not find a roadmap titled \"{target_role}\", so this follows the closest field: {fld['label']}."
    if weekly_hours < 6:
        summary += " At under 6 hours a week this usually takes longer than 90 days: treat each block as about two weeks."
    return {"target_role": target_role, "source": "template", "summary": summary, "weeks": weeks,
            "field": fld["label"], "resources": fld["creds"]}


def _template_roadmap(current_role: str | None, target_role: str, known_skills: list[str], weekly_hours: int) -> dict:
    fld, exact = find_field(target_role)
    if fld:
        return _field_roadmap(fld, current_role, target_role, known_skills, weekly_hours, exact)
    return _generic_roadmap(current_role, target_role, known_skills, weekly_hours)


def generate_roadmap(current_role: str | None, target_role: str, known_skills: list[str], weekly_hours: int) -> dict:
    fld, _exact = find_field(target_role)
    system_prompt = (
        "You are a career coach AI. Generate a realistic, personalized 90-day learning "
        "roadmap as STRICT JSON only (no markdown fences), matching exactly this schema: "
        '{"summary": string, "weeks": [{"week_range": string, "focus": string, '
        '"tasks": [string, ...], "milestone": string}]}. '
        "Produce 6-8 week blocks (e.g. 'Week 1-2'). Be specific and practical, referencing "
        "real skills, tools, and project ideas for the target role."
    )
    user_prompt = (
        f"Current role: {current_role or 'Student / early career'}\n"
        f"Target role: {target_role}\n"
        f"Known skills: {', '.join(known_skills) if known_skills else 'none listed'}\n"
        f"Available study time: {weekly_hours} hours/week\n"
        + (f"Field: {fld['label']}. Real credentials and resources to reference where they fit: {'; '.join(fld['creds'])}.\n" if fld else "")
        + "Generate the roadmap JSON now."
    )
    raw = ai_client.generate(system_prompt, user_prompt, max_tokens=1400)
    if raw:
        try:
            cleaned = raw.strip().strip("`")
            if cleaned.lower().startswith("json"):
                cleaned = cleaned[4:]
            data = json.loads(cleaned)
            return {
                "target_role": target_role,
                "source": "openai",
                "summary": data["summary"],
                "weeks": data["weeks"],
                "field": fld["label"] if fld else None,
                "resources": fld["creds"] if fld else [],
            }
        except Exception:
            pass  # fall through to template

    return _template_roadmap(current_role, target_role, known_skills, weekly_hours)
