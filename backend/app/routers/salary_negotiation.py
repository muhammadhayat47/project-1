"""Salary Negotiation Guide - resources for negotiating compensation.

The salary figures come from the same real-data engine as the Global Salary Map (official US wage statistics
from BLS OEWS, scaled to other countries with developer-survey ratios, live exchange rates and wage growth),
so the two pages never disagree. Nothing here is hard-coded or invented.
"""
from statistics import median

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import db_models, schemas
from app.security import get_current_user_optional
from app.services import live_data
from app.services.job_service import _CITY_COUNTRY
from app.services.market_salary import market_salary_points
from app.services.us_wages import us_wage_for_role

router = APIRouter(prefix="/api/salary-negotiation", tags=["salary-negotiation"])

_GLOBAL_WORDS = {"", "global", "worldwide", "any", "remote", "anywhere"}
_ALIASES = {
    "usa": "US", "us": "US", "america": "US", "united states of america": "US",
    "uk": "GB", "britain": "GB", "england": "GB", "great britain": "GB",
    "uae": "AE", "emirates": "AE",
}


def _country_code(location: str) -> str | None:
    """Country code for what the person typed (country name or code, common nicknames, big cities)."""
    key = (location or "").strip().lower()
    if key in _GLOBAL_WORDS:
        return None
    return _ALIASES.get(key) or live_data._location_code(location) or _CITY_COUNTRY.get(key)


def market_figures(role: str, location: str) -> dict:
    """Median pay, typical range and how much to trust it, for a role in a place (or worldwide)."""
    points = market_salary_points(role)
    code = _country_code(location)
    note = None
    if code:
        point = next((p for p in points if p["country_code"] == code), None)
    else:
        point = None
        if (location or "").strip().lower() not in _GLOBAL_WORDS:
            note = f"We do not have pay data for \"{location}\", so this is the worldwide median instead."
    if point:
        return {
            "median": point["current_salary_usd"],
            "low": point["salary_low_usd"],
            "high": point["salary_high_usd"],
            "confidence": point["confidence"],
            "basis": point["basis"],
            "note": note,
        }
    confidences = {p["confidence"] for p in points}
    return {
        "median": float(median(p["current_salary_usd"] for p in points)),
        "low": float(median(p["salary_low_usd"] for p in points)),
        "high": float(median(p["salary_high_usd"] for p in points)),
        # a worldwide median of 60 countries is only as good as its weakest inputs
        "confidence": "medium" if "medium" in confidences or "high" in confidences else "low",
        "basis": "Median across the 60 countries on the Salary Map (each from official US wages, scaled by country)",
        "note": note,
    }


@router.get("/guide/{role}", response_model=schemas.SalaryNegotiationGuideOut)
def get_salary_negotiation_guide(
    role: str,
    location: str = "Global",
    current_user: db_models.User | None = Depends(get_current_user_optional),
):
    """Get salary negotiation guide for a specific role and location."""

    figures = market_figures(role, location)

    negotiation_tips = [
        "Research the market rate before the interview",
        "Don't state a number first - let them make an offer",
        "Anchor your negotiation with data, not emotions",
        "Negotiate before accepting, not after",
        "Be ready to walk away from a lowball offer",
        "Consider total compensation, not just base salary",
        "Get everything in writing",
        "Negotiate timeline, remote flexibility, and other benefits too",
    ]

    benefits_to_negotiate = [
        "Sign-on bonus",
        "Stock options or equity",
        "Performance bonuses",
        "Flexible work hours",
        "Remote work options",
        "Professional development budget",
        "Unlimited PTO",
        "Health insurance coverage",
        "Relocation assistance",
        "Mentor or coach",
    ]

    red_flags = [
        "They won't discuss compensation range upfront",
        "They pressure you to decide immediately",
        "The role description is vague",
        "High turnover in the position",
        "No clear career growth path",
        "They ask for salary history instead of market rate",
        "Job description keeps changing",
        "No response to your questions or concerns",
    ]

    scripts = [
        {
            "scenario": "Responding to initial offer",
            "script": "Thank you for the offer. The role sounds great, and I'm excited about the opportunity. Before I can accept, I'd like to discuss the compensation package. Based on my research and experience, I was expecting [X range]. Can we discuss this further?"
        },
        {
            "scenario": "Asking for more",
            "script": "I appreciate the offer of [X]. Given my experience with [specific skills/achievements], and the current market rate for this role in [location], I'd like to request [higher number]. I believe this reflects my value to the team."
        },
        {
            "scenario": "Negotiating benefits",
            "script": "I'd like to keep the base salary at [X], but I'd like to negotiate some additional benefits. Would you be open to [remote work / flexible hours / professional development budget / extra vacation days]?"
        },
        {
            "scenario": "Handling low offer",
            "script": "I appreciate the offer, but it's below what I was expecting and what's standard for this role. Can you help me understand how you arrived at this number? I'd like to see if we can find a number that works for both of us."
        },
        {
            "scenario": "Closing the negotiation",
            "script": "I'm excited to join the team at [X salary + benefits]. Let's get this in writing. When can I expect the formal offer letter?"
        },
    ]

    return schemas.SalaryNegotiationGuideOut(
        role=role,
        location=location,
        median_salary=figures["median"],
        salary_range={"low": figures["low"], "high": figures["high"]},
        # No free official source splits pay by years of experience, so none is shown (never invented).
        by_experience={},
        confidence=figures["confidence"],
        basis=figures["basis"],
        note=figures["note"],
        us_benchmark=us_wage_for_role(role),
        negotiation_tips=negotiation_tips,
        benefits_to_negotiate=benefits_to_negotiate,
        red_flags=red_flags,
        scripts=scripts,
    )


@router.get("/calculator")
def salary_calculator(
    base_salary: float,
    stock_value: float | None = 0,
    bonus_pct: float | None = 0,
    location: str = "Global",
):
    """Calculate total compensation from components."""

    bonus = base_salary * (bonus_pct / 100) if bonus_pct else 0
    total_annual = base_salary + bonus + (stock_value or 0)
    monthly = total_annual / 12
    hourly = total_annual / 2080  # 52 weeks * 40 hours

    return {
        "base_salary": base_salary,
        "annual_bonus": bonus,
        "annual_stock": stock_value or 0,
        "total_annual_compensation": total_annual,
        "monthly_gross": monthly,
        "hourly_rate": hourly,
        "location": location,
    }


@router.get("/compare")
def compare_offers(
    offer1_base: float,
    offer1_bonus: float,
    offer2_base: float,
    offer2_bonus: float,
):
    """Compare two job offers."""

    offer1_total = offer1_base + offer1_bonus
    offer2_total = offer2_base + offer2_bonus

    difference = offer2_total - offer1_total
    percentage = (difference / offer1_total * 100) if offer1_total > 0 else 0

    return {
        "offer_1": {
            "base": offer1_base,
            "bonus": offer1_bonus,
            "total": offer1_total,
        },
        "offer_2": {
            "base": offer2_base,
            "bonus": offer2_bonus,
            "total": offer2_total,
        },
        "difference": difference,
        "percentage_difference": percentage,
        "better_offer": "offer_2" if difference > 0 else "offer_1",
    }
