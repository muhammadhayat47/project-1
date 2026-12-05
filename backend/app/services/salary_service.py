"""Global Salary Mapping module."""
from __future__ import annotations

from datetime import date

from app.services import live_data
from app.services.bls_projections import official_outlook
from app.services.us_wages import us_wage_for_role
from app.services.market_salary import (
    MAX_YEARS_AHEAD,
    market_salary_points,
    salary_trend_series,
    today_utc,
    trend_label,
)
from app.utils.taxonomy import COUNTRIES


def get_salary_map(role: str, years_ahead: int = 0, as_of: date | None = None) -> dict:
    """Salary map for `role`, as of today (moves with the market automatically)
    and optionally projected `years_ahead` years into the future."""
    years_ahead = max(0, min(MAX_YEARS_AHEAD, int(years_ahead)))
    today = as_of or today_utc()
    points = market_salary_points(role, years_ahead=years_ahead, as_of=today)

    median = lambda values: sorted(values)[len(values) // 2]  # noqa: E731
    global_median = median([p["median_salary_usd"] for p in points])
    global_current_median = median([p["current_salary_usd"] for p in points])
    avg_growth = round(sum(p["growth_pct_yearly"] for p in points) / len(points), 1)

    sources = [p["source"] for p in points]
    if "live" in sources:
        data_source = "live"
    elif "live-growth" in sources:
        data_source = "live-growth"
    else:
        data_source = "model"

    return {
        "role": role,
        "currency": "USD",
        "points": points,
        "global_median_usd": global_median,
        "global_current_median_usd": global_current_median,
        "as_of": today.isoformat(),
        "years_ahead": years_ahead,
        "forecast_year": today.year + years_ahead,
        "avg_growth_pct_yearly": avg_growth,
        "market_trend": trend_label(avg_growth / 100),
        "data_source": data_source,
        "live_countries": sum(1 for s in sources if s != "model"),
        "us_benchmark": us_wage_for_role(role),  # the official US statistic behind the numbers, or None
        "us_outlook": official_outlook(role),  # the official US job outlook 2025-35, or None
        "last_live_refresh": live_data.last_refresh_iso(),
    }


def get_salary_trend(role: str, country_code: str | None = None) -> dict:
    """Salary over time (last 12 months, today, next 10 years) for one country,
    or the global median when no country is given."""
    country_name = "Global median"
    code = None
    if country_code:
        match = next((c for c in COUNTRIES if c["code"].upper() == country_code.upper()), None)
        if match:
            code = match["code"]
            country_name = match["country"]
    return {
        "role": role,
        "country": country_name,
        "country_code": code,
        "series": salary_trend_series(role, code),
    }
