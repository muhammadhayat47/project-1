"""Pydantic request/response schemas shared across routers."""
import re
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator


# ---- Auth -------------------------------------------------------------
def _normalize_email(v: str) -> str:
    """Emails are case-insensitive in practice — store and compare them lowercase
    so `Ali@x.com` and `ali@x.com` are the same account."""
    return v.strip().lower()


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, v: str) -> str:
        return _normalize_email(v)

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not re.search(r"[A-Za-z]", v) or not re.search(r"\d", v):
            raise ValueError("Password must contain at least one letter and one number.")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, v: str) -> str:
        return _normalize_email(v)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, v: str) -> str:
        return _normalize_email(v)


class ForgotPasswordOut(BaseModel):
    message: str
    # Only populated outside production (no SMTP configured) so the reset
    # flow stays testable without a mail provider. Never sent in prod.
    debug_reset_token: str | None = None


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not re.search(r"[A-Za-z]", v) or not re.search(r"\d", v):
            raise ValueError("Password must contain at least one letter and one number.")
        return v


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    target_role: str | None = None
    target_location: str | None = None

    class Config:
        from_attributes = True


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---- Hiring analytics ---------------------------------------------------
class ForecastPoint(BaseModel):
    period: str
    value: float
    lower: float
    upper: float


class HiringForecastOut(BaseModel):
    role: str
    location: str
    history: list[ForecastPoint]
    forecast: list[ForecastPoint]
    monthly_growth_rate_pct: float
    hiring_momentum: str  # "Accelerating" | "Stable" | "Cooling"
    top_hiring_companies: list[dict]
    # Live-market fields (all optional, so older clients keep working)
    as_of: str | None = None
    data_source: str = "model"  # "model" | "live-macro" | "live-jobs"
    market_signal_pct: float = 0.0
    market_signal_note: str | None = None
    last_live_refresh: str | None = None
    month_to_date: dict | None = None
    # The hiring history is simulated demo data; the UI should say so.
    history_is_simulated: bool = True
    data_note: str | None = None
    # "live" = real companies with open vacancies right now (each row links to a real posting);
    # "sample" = simulated names, shown only as an illustration and never clickable.
    top_companies_source: str = "sample"
    # Real-data fields: the chart is built from job postings recorded in the database.
    has_real_data: bool = False  # True only when the chart/forecast come from enough real postings
    period_unit: str = "month"  # "week" for real recorded data, "month" for the simulated demo series
    records_stored: int | None = None  # real postings recorded so far (all roles)
    recording_since: str | None = None  # ISO date recording started
    early_data: bool = False  # real counts drawn without a forecast (not enough history for one yet)
    suggested_roles: list[dict] = []  # [{role, postings}]: roles that already have real data


# ---- Salary map ---------------------------------------------------------
class SalaryPoint(BaseModel):
    country: str
    country_code: str
    lat: float
    lon: float
    median_salary_usd: float
    remote_share_pct: float
    demand_index: float
    # Market-aware fields (salary moves with the calendar and can be projected ahead)
    current_salary_usd: float | None = None
    growth_pct_yearly: float = 0.0
    change_vs_today_pct: float = 0.0
    trend: str = "Stable"  # Rising | Stable | Cooling
    source: str = "model"  # model | live-growth (real wage growth) | live (real job-board data)
    salary_low_usd: float | None = None  # typical range: low end
    salary_high_usd: float | None = None  # typical range: high end
    confidence: str = "low"  # high (live data) | medium (2025 survey) | low (rough estimate)
    basis: str = ""  # what the number is based on, in plain words
    fx_change_pct: float = 0.0  # how exchange rates moved this country's pay in USD since mid-2025


class SalaryMapOut(BaseModel):
    role: str
    currency: str
    points: list[SalaryPoint]
    global_median_usd: float
    global_current_median_usd: float | None = None
    as_of: str | None = None
    years_ahead: int = 0
    forecast_year: int | None = None
    avg_growth_pct_yearly: float = 0.0
    market_trend: str = "Stable"
    data_source: str = "model"  # model | live-growth | live
    live_countries: int = 0
    us_benchmark: dict | None = None  # official US wage statistic (BLS OEWS) behind the map, if one fits this job title
    us_outlook: dict | None = None  # official US job outlook 2025-35 (BLS Employment Projections), if one fits
    last_live_refresh: str | None = None


class SalaryTrendPoint(BaseModel):
    label: str
    salary_usd: float
    kind: str  # past | today | projected


class SalaryTrendOut(BaseModel):
    role: str
    country: str
    country_code: str | None = None
    series: list[SalaryTrendPoint]


# ---- Skill gap ------------------------------------------------------------
class SkillGapRequest(BaseModel):
    resume_text: str
    job_description: str


class SkillGapOut(BaseModel):
    match_score_pct: float
    matched_skills: list[str]
    missing_skills: list[str]
    resume_skill_count: int
    jd_skill_count: int
    recommended_courses: list[dict]
    note: str | None = None  # e.g. when the job text had no recognisable skills and the score is text similarity only


# ---- Risk assessment ------------------------------------------------------
class RiskRequest(BaseModel):
    job_title: str
    job_description: str | None = None


class RiskOut(BaseModel):
    job_title: str
    risk_level: str  # Low | Medium | High
    risk_score_pct: float
    probability_breakdown: dict
    drivers: list[str]
    resilience_tips: list[str]
    # How the answer was produced, and how far to trust it (see risk_service.py).
    basis: str = "known_job"  # known_job (scores stored for this job) | estimated (from similar known jobs)
    confidence: str = "high"  # high | medium | low | very_low
    similar_jobs: list[str] = []  # the known jobs an estimate leaned on
    note: str | None = None
    # Official US outlook for this kind of job (BLS Employment Projections), or None if no official category fits.
    official_outlook: dict | None = None


# ---- Career copilot ---------------------------------------------------
class RoadmapRequest(BaseModel):
    current_role: str | None = None
    target_role: str
    known_skills: list[str] = []
    weekly_hours: int = Field(default=8, ge=1, le=60)


class RoadmapWeek(BaseModel):
    week_range: str
    focus: str
    tasks: list[str]
    milestone: str


class RoadmapOut(BaseModel):
    target_role: str
    source: str  # "openai" | "template"
    summary: str
    weeks: list[RoadmapWeek]
    field: str | None = None  # the profession this roadmap follows, e.g. "Data science"
    resources: list[str] = []  # real courses, certificates and practice sites for the field


# ---- Auto-apply agent ---------------------------------------------------
class JobListing(BaseModel):
    id: str
    title: str
    company: str
    location: str
    remote: bool
    salary_usd: float | None
    description: str
    apply_url: str
    posted_days_ago: int
    match_score_pct: float | None = None
    posted_on: str | None = None  # ISO date the listing went up
    source: str = "demo"  # "live" (real job board) | "demo" (built-in feed)
    source_name: str | None = None  # which job board a live listing came from (e.g. "Remotive")


class JobMatchRequest(BaseModel):
    resume_text: str
    target_role: str
    target_location: str | None = None
    remote_only: bool = False
    max_results: int = Field(default=12, ge=1, le=50)


class JobMatchOut(BaseModel):
    query_role: str
    total_considered: int
    jobs: list[JobListing]
    data_source: str = "demo"  # "live" | "demo"
    sources: list[str] = []  # job boards the live listings came from, for attribution
    notice: str | None = None  # plain-language note, e.g. when nothing real was found in the place asked for
    board_links: list[dict] = []  # {name, url}: local job-board searches for this role + place
    fetched_at: str | None = None


class VacanciesOut(BaseModel):
    """Real open vacancies for one role (Career Copilot page). Never contains sample jobs."""
    role: str
    jobs: list[JobListing]
    sources: list[str] = []  # job boards the listings came from, for attribution
    notice: str | None = None  # plain-language note when nothing (or only remote work) was found
    board_links: list[dict] = []  # {name, url}: search pages on big job boards for this role
    fetched_at: str | None = None


class ApplyRequest(BaseModel):
    job: JobListing
    resume_text: str
    tone: str = "professional"  # professional | enthusiastic | concise


class ApplyOut(BaseModel):
    job_title: str
    company: str
    cover_letter: str
    source: str  # "openai" | "template"
    resume_bullet_suggestions: list[str]


# ---- Interview Prep Module -----------------------------------------------
class InterviewPrepRequest(BaseModel):
    job_title: str
    company: str
    interview_date: datetime | None = None
    interview_type: str | None = None  # phone | video | onsite | panel
    notes: str | None = None


class InterviewPrepOut(BaseModel):
    id: int
    job_title: str
    company: str
    interview_date: datetime | None
    interview_type: str | None
    notes: str | None
    prep_status: str
    created_at: datetime

    class Config:
        from_attributes = True


class InterviewQuestionOut(BaseModel):
    id: int
    category: str  # "behavioral" | "technical" | "situational" | "role-specific"
    question: str
    role: str | None
    company: str | None
    tips: list[str]


class MockInterviewOut(BaseModel):
    question: str
    category: str
    tips: list[str]
    sample_answer: str
    common_mistakes: list[str]


# ---- Salary Negotiation Guide -------------------------------------------
class SalaryNegotiationGuideOut(BaseModel):
    role: str
    location: str
    median_salary: float
    salary_range: dict  # {"low": x, "high": y}: the typical range around the median (not exact percentiles)
    by_experience: dict = {}  # empty: no free official source splits pay by experience, so none is invented
    confidence: str = "low"  # high | medium | low: how far to trust the figures
    basis: str = ""  # what the figures are based on, in plain words
    note: str | None = None  # e.g. when the place typed is unknown and the worldwide figure is shown
    us_benchmark: dict | None = None  # the official US wage statistic (BLS) behind the numbers, if one fits
    negotiation_tips: list[str]
    benefits_to_negotiate: list[str]
    red_flags: list[str]
    scripts: list[dict]  # {"scenario": "...", "script": "..."}


# ---- Dashboard Enhancements -------------------------------------------
class DashboardSummaryOut(BaseModel):
    signed_in: bool
    full_name: str | None = None
    target_role: str | None = None
    resumes_uploaded: int
    roadmaps_generated: int
    applications_in_queue: int
    applications_applied: int
    latest_roadmap_role: str | None = None
    # New fields
    applications_interviewing: int = 0
    applications_offered: int = 0
    upcoming_interviews: int = 0
    success_rate_pct: float = 0.0

    class Config:
        from_attributes = True

