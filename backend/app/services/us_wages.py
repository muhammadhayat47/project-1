"""
Real, official US wage statistics used as the anchor for every salary in the app.

Source
------
U.S. Bureau of Labor Statistics (BLS), Occupational Employment and Wage Statistics (OEWS),
May 2025 national estimates, Table 1 of the OEWS news release
(https://www.bls.gov/news.release/ocwage.t01.htm). BLS publishes these every spring from a survey
of about 1.1 million employers. OEWS is the standard US source for pay by occupation.

What is stored
--------------
For each occupation: the median hourly wage and the mean annual wage, copied from that table.
The median ANNUAL wage is the median hourly wage x 2,080 hours (a full-time year), rounded to
the nearest $10; that is exactly how BLS itself derives annual wages from hourly ones. Two
published annual medians are used directly where BLS or its re-publishers state them
(software developers $135,980, data scientists $120,230). A few occupations (teachers) have no
hourly median because they are paid on a school-year basis; for those the MEAN annual wage is used
and clearly labelled as a mean.

Honest limits
-------------
  * This is United States data. Other countries are scaled from it using real developer-survey
    ratios (see salary_benchmarks.py); only the US figure is an official statistic.
  * BLS has no category for many modern job titles (data analyst, DevOps engineer, product
    manager...). Those are mapped to the closest official occupation and labelled "closest";
    titles with no sensible match return None and the app says it is an estimate.
  * OEWS is employer-reported base wages: it excludes most bonuses and equity, so it reads lower
    than tech-company "total compensation" sites.
  * Refresh once a year: BLS publishes the next OEWS release each spring.
"""
from __future__ import annotations

import re

BLS_VINTAGE = "May 2025"
BLS_SOURCE = (
    "U.S. Bureau of Labor Statistics, Occupational Employment and Wage Statistics (OEWS), "
    "May 2025 national estimates"
)
FULL_TIME_HOURS = 2080

# occupation title -> (median hourly wage USD or None, mean annual wage USD)
OEWS: dict[str, tuple[float | None, int]] = {
    # Computer and mathematical
    "Software developers": (65.38, 148100),
    "Software quality assurance analysts and testers": (50.14, 111490),
    "Web developers": (44.54, 98770),
    "Web and digital interface designers": (50.00, 117490),
    "Computer programmers": (48.26, 105170),
    "Computer systems analysts": (50.89, 114610),
    "Information security analysts": (62.11, 132510),
    "Computer and information research scientists": (67.45, 153930),
    "Computer user support specialists": (29.74, 67330),
    "Computer network support specialists": (36.64, 81870),
    "Computer network architects": (64.45, 139580),
    "Database administrators": (50.30, 110090),
    "Database architects": (67.07, 144440),
    "Network and computer systems administrators": (47.66, 103680),
    "Computer hardware engineers": (77.76, 162670),
    "Data scientists": (57.80, 126800),
    "Operations research analysts": (42.76, 99730),
    "Statisticians": (50.79, 115700),
    "Actuaries": (62.50, 141480),
    # Management and business
    "Computer and information systems managers": (84.20, 192160),
    "General and operations managers": (50.85, 134940),
    "Marketing managers": (80.19, 177770),
    "Construction managers": (55.28, 124360),
    "Management analysts": (48.97, 113790),
    "Project management specialists": (49.19, 110740),
    "Logisticians": (39.58, 89730),
    "Buyers and purchasing agents": (37.36, 83770),
    "Compliance officers": (38.81, 88400),
    "Market research analysts and marketing specialists": (37.87, 89490),
    "Human resources specialists": (36.51, 81990),
    "Financial and investment analysts": (49.40, 116800),
    "Accountants and auditors": (40.23, 94750),
    "Economists": (59.96, 142130),
    # Media, design and writing
    "Technical writers": (43.46, 96970),
    "Writers and authors": (36.98, 86090),
    "Editors": (37.46, 90060),
    "Public relations specialists": (35.94, 84120),
    "Graphic designers": (30.27, 70560),
    "Interior designers": (32.31, 74540),
    "Special effects artists and animators": (49.06, 112870),
    "Film and video editors": (36.26, 86130),
    "Producers and directors": (43.44, 113300),
    "Art directors": (55.22, 129440),
    "Commercial and industrial designers": (40.34, 93260),
    "Fashion designers": (38.92, 91230),
    # Engineering and architecture
    "Civil engineers": (48.48, 108670),
    "Mechanical engineers": (50.05, 113610),
    "Electrical engineers": (58.00, 125100),
    "Electronics engineers, except computer": (62.60, 137280),
    "Industrial engineers": (49.25, 109900),
    "Aerospace engineers": (64.89, 142060),
    "Chemical engineers": (60.12, 129980),
    "Architects, except landscape and naval": (47.73, 106260),
    "Landscape architects": (38.40, 88780),
    # Health
    "Registered nurses": (46.90, 101420),
    "Nurse practitioners": (63.61, 137300),
    "Physicians": (130.33, 277260),
    "Pharmacists": (67.75, 140920),
    "Dentists": (84.67, 202280),
    "Physical therapists": (49.40, 105280),
    "Veterinarians": (62.55, 142680),
    # Law, education, social
    "Lawyers": (76.76, 185840),
    "Paralegals and legal assistants": (30.24, 69700),
    "Social workers": (29.70, 67540),
    "Tutors": (20.84, 48050),
    "Elementary school teachers, except special education": (None, 72650),
    "Secondary school teachers, except special and career/technical education": (None, 76320),
    # Sales and customer service
    "Customer service representatives": (21.53, 46590),
    "Sales representatives of services, except advertising, insurance, financial services, and travel": (33.65, 82430),
    "Sales representatives, wholesale and manufacturing, technical and scientific products": (50.44, 119730),
    "Sales engineers": (60.05, 130140),
    # Office and trades
    "Bookkeeping, accounting, and auditing clerks": (24.36, 53560),
    "Data entry keyers": (19.88, 43310),
    "Electricians": (30.38, 71490),
    "Plumbers, pipefitters, and steamfitters": (30.67, 72170),
    "Carpenters": (29.12, 65630),
}

# Published annual medians stated directly by BLS (Employment Projections Table 1.2, "Median annual wage,
# dollars, 2025", released August 2026). Used instead of hourly x 2,080 wherever BLS states them, so
# these are exact official numbers, and they also cover school-year jobs such as teachers.
_PUBLISHED_MEDIAN_ANNUAL = {
    "Software developers": 135_980,
    "Data scientists": 120_230,
    "Software quality assurance analysts and testers": 104_300,
    "Web developers": 92_650,
    "Web and digital interface designers": 104_000,
    "Computer programmers": 100_390,
    "Computer systems analysts": 105_850,
    "Information security analysts": 129_180,
    "Computer and information research scientists": 140_300,
    "Computer user support specialists": 61_860,
    "Computer network support specialists": 76_220,
    "Computer network architects": 134_050,
    "Database administrators": 104_620,
    "Database architects": 139_500,
    "Network and computer systems administrators": 99_130,
    "Computer hardware engineers": 161_740,
    "Operations research analysts": 88_940,
    "Statisticians": 105_650,
    "Actuaries": 130_000,
    "Computer and information systems managers": 175_140,
    "General and operations managers": 105_770,
    "Marketing managers": 166_790,
    "Construction managers": 114_990,
    "Management analysts": 101_860,
    "Project management specialists": 102_320,
    "Logisticians": 82_320,
    "Buyers and purchasing agents": 77_710,
    "Compliance officers": 80_730,
    "Market research analysts and marketing specialists": 78_760,
    "Human resources specialists": 75_940,
    "Financial and investment analysts": 102_740,
    "Accountants and auditors": 83_680,
    "Economists": 124_720,
    "Technical writers": 90_390,
    "Writers and authors": 76_910,
    "Editors": 77_920,
    "Public relations specialists": 74_750,
    "Graphic designers": 62_960,
    "Interior designers": 67_190,
    "Special effects artists and animators": 102_030,
    "Film and video editors": 75_420,
    "Producers and directors": 90_360,
    "Art directors": 114_850,
    "Commercial and industrial designers": 83_910,
    "Fashion designers": 80_960,
    "Civil engineers": 100_840,
    "Mechanical engineers": 104_110,
    "Electrical engineers": 120_630,
    "Electronics engineers, except computer": 130_220,
    "Industrial engineers": 102_440,
    "Aerospace engineers": 134_960,
    "Chemical engineers": 125_040,
    "Architects, except landscape and naval": 99_280,
    "Landscape architects": 79_870,
    "Registered nurses": 97_550,
    "Nurse practitioners": 132_300,
    "Physicians": 271_090,
    "Pharmacists": 140_910,
    "Dentists": 176_110,
    "Physical therapists": 102_760,
    "Veterinarians": 130_100,
    "Lawyers": 159_670,
    "Paralegals and legal assistants": 62_890,
    "Social workers": 61_780,
    "Tutors": 43_350,
    "Elementary school teachers, except special education": 63_970,
    "Secondary school teachers, except special and career/technical education": 72_040,
}

_S = "Software developers"
_SALES = "Sales representatives of services, except advertising, insurance, financial services, and travel"

# job title (lowercase) -> (official occupation, "exact" | "closest")
ROLE_TO_OEWS: dict[str, tuple[str, str]] = {
    # software
    "software engineer": (_S, "exact"), "software developer": (_S, "exact"),
    "backend developer": (_S, "closest"), "full stack developer": (_S, "closest"),
    "mobile app developer": (_S, "closest"), "game developer": (_S, "closest"),
    "blockchain developer": (_S, "closest"), "devops engineer": (_S, "closest"),
    "site reliability engineer": (_S, "closest"), "cloud engineer": (_S, "closest"),
    "frontend developer": ("Web developers", "closest"), "web developer": ("Web developers", "exact"),
    "computer programmer": ("Computer programmers", "exact"), "programmer": ("Computer programmers", "exact"),
    "qa engineer": ("Software quality assurance analysts and testers", "exact"),
    # data
    "data scientist": ("Data scientists", "exact"),
    "machine learning engineer": ("Computer and information research scientists", "closest"),
    "ai engineer": ("Computer and information research scientists", "closest"),
    "research scientist": ("Computer and information research scientists", "closest"),
    "data engineer": ("Database architects", "closest"),
    "data analyst": ("Operations research analysts", "closest"),
    "business intelligence analyst": ("Data scientists", "closest"),
    "statistician": ("Statisticians", "exact"),
    "business analyst": ("Management analysts", "closest"),
    "management consultant": ("Management analysts", "exact"),
    "systems analyst": ("Computer systems analysts", "exact"),
    # security and IT
    "cybersecurity analyst": ("Information security analysts", "exact"),
    "penetration tester": ("Information security analysts", "closest"),
    "security engineer": ("Information security analysts", "closest"),
    "information security manager": ("Computer and information systems managers", "closest"),
    "it support specialist": ("Computer user support specialists", "exact"),
    "technical support engineer": ("Computer user support specialists", "closest"),
    "it manager": ("Computer and information systems managers", "exact"),
    "systems administrator": ("Network and computer systems administrators", "exact"),
    "network engineer": ("Computer network architects", "closest"),
    "cloud architect": ("Computer network architects", "closest"),
    "solutions architect": ("Computer network architects", "closest"),
    "database administrator": ("Database administrators", "exact"),
    "embedded systems engineer": ("Electronics engineers, except computer", "closest"),
    # product, project, design
    "project manager": ("Project management specialists", "exact"),
    "scrum master": ("Project management specialists", "closest"),
    "program manager": ("Project management specialists", "closest"),
    "ui/ux designer": ("Web and digital interface designers", "exact"),
    "product designer": ("Web and digital interface designers", "closest"),
    "graphic designer": ("Graphic designers", "exact"),
    "interior designer": ("Interior designers", "exact"),
    "animator": ("Special effects artists and animators", "exact"),
    "video editor": ("Film and video editors", "exact"),
    # marketing, content, business
    "digital marketing specialist": ("Market research analysts and marketing specialists", "closest"),
    "seo specialist": ("Market research analysts and marketing specialists", "closest"),
    "social media manager": ("Market research analysts and marketing specialists", "closest"),
    "marketing manager": ("Marketing managers", "exact"),
    "content writer": ("Writers and authors", "closest"),
    "technical writer": ("Technical writers", "exact"),
    "financial analyst": ("Financial and investment analysts", "exact"),
    "investment analyst": ("Financial and investment analysts", "exact"),
    "accountant": ("Accountants and auditors", "exact"), "auditor": ("Accountants and auditors", "exact"),
    "bookkeeper": ("Bookkeeping, accounting, and auditing clerks", "exact"),
    "hr generalist": ("Human resources specialists", "exact"),
    "recruiter": ("Human resources specialists", "closest"),
    "operations manager": ("General and operations managers", "exact"),
    "supply chain analyst": ("Logisticians", "closest"),
    "economist": ("Economists", "exact"), "actuary": ("Actuaries", "exact"),
    "sales executive": (_SALES, "closest"), "account manager": (_SALES, "closest"),
    "sales engineer": ("Sales engineers", "exact"),
    "customer support specialist": ("Customer service representatives", "exact"),
    "customer service representative": ("Customer service representatives", "exact"),
    "data entry clerk": ("Data entry keyers", "exact"),
    # engineering
    "civil engineer": ("Civil engineers", "exact"), "mechanical engineer": ("Mechanical engineers", "exact"),
    "electrical engineer": ("Electrical engineers", "exact"),
    "industrial engineer": ("Industrial engineers", "exact"),
    "aerospace engineer": ("Aerospace engineers", "exact"),
    "chemical engineer": ("Chemical engineers", "exact"),
    "construction manager": ("Construction managers", "exact"),
    "architect": ("Architects, except landscape and naval", "exact"),
    # health, law, education, trades
    "registered nurse": ("Registered nurses", "exact"), "nurse": ("Registered nurses", "exact"),
    "nurse practitioner": ("Nurse practitioners", "exact"),
    "doctor": ("Physicians", "closest"), "physician": ("Physicians", "exact"),
    "pharmacist": ("Pharmacists", "exact"), "dentist": ("Dentists", "exact"),
    "physical therapist": ("Physical therapists", "exact"), "veterinarian": ("Veterinarians", "exact"),
    "lawyer": ("Lawyers", "exact"), "paralegal": ("Paralegals and legal assistants", "exact"),
    "social worker": ("Social workers", "exact"), "tutor": ("Tutors", "exact"),
    "teacher": ("Elementary school teachers, except special education", "closest"),
    "electrician": ("Electricians", "exact"), "plumber": ("Plumbers, pipefitters, and steamfitters", "exact"),
    "carpenter": ("Carpenters", "exact"),
}


def _norm(text: str) -> str:
    t = re.sub(r"[^a-z0-9/+ ]", " ", (text or "").lower())
    t = re.sub(r"\b(senior|junior|jr|sr|lead|principal|staff|associate|entry level|intern|trainee|remote)\b", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _singular(text: str) -> str:
    return re.sub(r"s\b", "", text)


def median_annual(title: str) -> tuple[int, str]:
    """(annual wage in USD, "median" | "mean") for an official occupation title."""
    hourly, mean_annual = OEWS[title]
    if title in _PUBLISHED_MEDIAN_ANNUAL:
        return _PUBLISHED_MEDIAN_ANNUAL[title], "median"
    if hourly:
        return int(round(hourly * FULL_TIME_HOURS, -1)), "median"
    return mean_annual, "mean"


def _record(title: str, match: str) -> dict:
    wage, statistic = median_annual(title)
    return {
        "median_annual_usd": wage,
        "statistic": statistic,
        "occupation": title,
        "match": match,  # "exact" | "closest" | "title"
        "vintage": BLS_VINTAGE,
        "source": BLS_SOURCE,
    }


def us_wage_for_role(role: str) -> dict | None:
    """Official US annual wage for a job title, or None when no official occupation fits."""
    key = _norm(role)
    if not key:
        return None
    if key in ROLE_TO_OEWS:
        title, match = ROLE_TO_OEWS[key]
        return _record(title, match)

    # a known job title appears inside what was typed ("remote python software engineer")
    inside = [k for k in ROLE_TO_OEWS if len(k) >= 5 and re.search(rf"(?<![a-z0-9]){re.escape(k)}(?![a-z0-9])", key)]
    if inside:
        title, match = ROLE_TO_OEWS[max(inside, key=len)]
        return _record(title, match)

    # the typed title matches an official occupation title ("pharmacists", "actuaries")
    target = _singular(key)
    for title in OEWS:
        official = _singular(_norm(title))
        if target == official:
            return _record(title, "title")
        if len(official.split()) >= 2 and re.search(rf"(?<![a-z0-9]){re.escape(official)}(?![a-z0-9])", target):
            return _record(title, "title")
    return None
