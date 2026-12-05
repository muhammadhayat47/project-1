"""
Official US job outlook (BLS Employment Projections), used wherever the app talks about a job's future.

Source
------
U.S. Bureau of Labor Statistics, Employment Projections, "Table 1.2 Occupational projections,
2025-35, and worker characteristics, 2025" (https://www.bls.gov/emp/tables/occupational-projections-and-
characteristics.htm, released August 2026). BLS builds these 10-year projections for more than 800
occupations from its national employment matrix and macroeconomic model.

For each occupation: the projected % change in employment 2025-35, the average number of
openings per year (new jobs plus workers who retire or switch occupations; BLS gives it in thousands),
and what an entrant typically needs (education, related experience).

Honest limits
-------------
  * These are projections under BLS assumptions, not guarantees, and they describe the United States.
  * They are for official occupations. Modern titles with no official category (e.g. "data analyst",
    "DevOps engineer") use the closest one, and say so ("closest" match).
  * Only occupations in BLS major groups 11-33 (management through protective service) are stored so
    far; jobs in sales, office, construction and trades return None rather than a guess.
"""
from __future__ import annotations

from app.services.us_wages import us_wage_for_role

PERIOD = "2025-35"
PUBLISHED = "August 2026"
ALL_OCCUPATIONS_GROWTH_PCT = 3.5
ALL_OCCUPATIONS_OPENINGS = 17_461_800
SOURCE = (
    "U.S. Bureau of Labor Statistics, Employment Projections 2025-35 (Table 1.2, released August 2026)"
)

_DOC = "Doctoral or professional degree"
_BA = "Bachelor's degree"

# occupation title (same wording as us_wages.OEWS) ->
#   (projected % change 2025-35, annual openings in thousands, typical entry education, related experience)
PROJECTIONS: dict[str, tuple[float, float, str, str]] = {
    # computer and mathematical
    "Software developers": (10.2, 95.3, _BA, "None"),
    "Software quality assurance analysts and testers": (5.7, 10.7, _BA, "None"),
    "Web developers": (3.8, 5.3, _BA, "None"),
    "Web and digital interface designers": (6.0, 8.3, _BA, "None"),
    "Computer programmers": (-7.3, 4.4, _BA, "None"),
    "Computer systems analysts": (7.9, 32.9, _BA, "None"),
    "Information security analysts": (21.0, 14.1, _BA, "Less than 5 years"),
    "Computer and information research scientists": (21.8, 2.9, "Master's degree", "None"),
    "Computer user support specialists": (-3.5, 39.7, "Some college, no degree", "None"),
    "Computer network support specialists": (1.2, 9.0, "Associate's degree", "None"),
    "Computer network architects": (7.7, 9.6, _BA, "5 years or more"),
    "Database administrators": (-0.1, 3.3, _BA, "None"),
    "Database architects": (9.4, 3.9, _BA, "Less than 5 years"),
    "Network and computer systems administrators": (-4.1, 13.4, _BA, "None"),
    "Computer hardware engineers": (9.1, 4.1, _BA, "None"),
    "Data scientists": (34.6, 24.8, _BA, "None"),
    "Operations research analysts": (11.9, 7.5, _BA, "None"),
    "Statisticians": (11.0, 1.9, "Master's degree", "None"),
    "Actuaries": (9.2, 1.5, _BA, "None"),
    # management and business
    "Computer and information systems managers": (15.8, 53.5, _BA, "5 years or more"),
    "General and operations managers": (5.0, 285.0, _BA, "5 years or more"),
    "Marketing managers": (6.9, 34.0, _BA, "5 years or more"),
    "Construction managers": (9.1, 49.7, _BA, "None"),
    "Management analysts": (10.1, 94.1, _BA, "Less than 5 years"),
    "Project management specialists": (6.7, 76.5, _BA, "None"),
    "Logisticians": (17.6, 26.6, _BA, "None"),
    "Buyers and purchasing agents": (6.0, 47.2, _BA, "None"),
    "Compliance officers": (3.8, 32.7, _BA, "None"),
    "Market research analysts and marketing specialists": (7.0, 82.0, _BA, "None"),
    "Human resources specialists": (6.4, 73.7, _BA, "None"),
    "Financial and investment analysts": (7.2, 24.7, _BA, "None"),
    "Accountants and auditors": (5.0, 115.3, _BA, "None"),
    "Economists": (4.7, 1.1, "Master's degree", "None"),
    # media, design, writing
    "Technical writers": (0.8, 3.2, _BA, "Less than 5 years"),
    "Writers and authors": (-0.3, 11.9, _BA, "None"),
    "Editors": (-1.1, 7.9, _BA, "Less than 5 years"),
    "Public relations specialists": (1.8, 23.0, _BA, "None"),
    "Graphic designers": (-1.7, 16.0, _BA, "None"),
    "Interior designers": (2.7, 7.7, _BA, "None"),
    "Special effects artists and animators": (-0.3, 4.2, _BA, "None"),
    "Film and video editors": (3.7, 3.1, _BA, "None"),
    "Producers and directors": (4.0, 12.1, _BA, "Less than 5 years"),
    "Art directors": (4.2, 12.2, _BA, "5 years or more"),
    "Commercial and industrial designers": (2.4, 2.8, _BA, "None"),
    "Fashion designers": (0.1, 2.5, _BA, "None"),
    # engineering and architecture
    "Civil engineers": (6.4, 22.7, _BA, "None"),
    "Mechanical engineers": (11.2, 17.8, _BA, "None"),
    "Electrical engineers": (9.9, 11.4, _BA, "None"),
    "Electronics engineers, except computer": (3.7, 4.9, _BA, "None"),
    "Industrial engineers": (12.4, 23.1, _BA, "None"),
    "Aerospace engineers": (8.3, 3.8, _BA, "None"),
    "Chemical engineers": (4.7, 1.1, _BA, "None"),
    "Architects, except landscape and naval": (4.3, 6.9, _BA, "None (plus internship)"),
    "Landscape architects": (4.4, 1.7, _BA, "None (plus internship)"),
    # health
    "Registered nurses": (5.6, 180.8, _BA, "None"),
    "Nurse practitioners": (41.0, 29.4, "Master's degree", "None"),
    "Physicians": (3.6, 20.8, _DOC, "None (plus residency)"),
    "Pharmacists": (5.2, 12.5, _DOC, "None"),
    "Dentists": (5.6, 4.8, _DOC, "None"),
    "Physical therapists": (11.9, 13.4, _DOC, "None"),
    "Veterinarians": (9.4, 3.1, _DOC, "None"),
    # law, education, social
    "Lawyers": (4.7, 28.7, _DOC, "None"),
    "Paralegals and legal assistants": (-0.3, 40.8, "Associate's degree", "None"),
    "Social workers": (6.2, 69.1, "Bachelor's or master's degree", "None"),
    "Tutors": (-0.2, 34.2, "Some college, no degree", "None"),
    "Elementary school teachers, except special education": (-0.4, 87.5, _BA, "None"),
    "Secondary school teachers, except special and career/technical education": (-0.2, 63.5, _BA, "None"),
}


def growth_label(pct: float) -> str:
    """The app's plain-language reading of a growth rate against the 3.5% all-occupations average."""
    if pct < 0:
        return "Projected to decline"
    if pct < ALL_OCCUPATIONS_GROWTH_PCT:
        return "Slower than average"
    if pct < 5.5:
        return "About average"
    if pct < 10:
        return "Faster than average"
    return "Much faster than average"


def official_outlook(role: str) -> dict | None:
    """The official US outlook for a job title, or None when no official occupation fits it (or
    it is outside the groups stored so far)."""
    wage = us_wage_for_role(role)
    if not wage:
        return None
    row = PROJECTIONS.get(wage["occupation"])
    if not row:
        return None
    growth, openings_k, education, experience = row
    return {
        "occupation": wage["occupation"],
        "match": wage["match"],  # exact | closest | title
        "period": PERIOD,
        "growth_pct": growth,
        "all_occupations_growth_pct": ALL_OCCUPATIONS_GROWTH_PCT,
        "label": growth_label(growth),
        "openings_per_year": int(round(openings_k * 1000)),
        "education": education,
        "experience": experience,
        "published": PUBLISHED,
        "source": SOURCE,
    }
