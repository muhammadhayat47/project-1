"""
Time-aware salary model.

The base salaries in `seed_data.ROLE_BASE_SALARY_USD` are a fixed snapshot
(mid-2025). Real pay does not stand still, so this module moves every number
forward with the calendar:

  * Yearly growth  - each role has its own market momentum (AI / cloud / security
    roles grow fastest, routine roles that are easy to automate grow slowest) and
    each country has its own wage growth (lower-cost economies grow faster in
    nominal terms). Salary compounds from the snapshot date up to *today*, so the
    numbers change automatically as time passes - nobody has to edit anything.
  * Market wave    - a small seasonal + month-to-month fluctuation on top, so the
    map also "breathes" with the market from one month to the next.
  * Future outlook - `years_ahead` projects the same growth 1-10 years forward.

Everything is deterministic for a given (role, country, calendar month), so
repeated requests in the same month return identical numbers (stable demos, no
flicker), but the figures drift as the months and years go by.

Live data: on top of this model, `live_data` blends in real numbers when they are
available - the World Bank's latest inflation / GDP growth (real wage-growth
signal for each country) and, when Adzuna keys are set, the real advertised
salary and job count for the role in each country. If a live source is down the
model above simply carries on, so the map never breaks.
"""
from __future__ import annotations

import math
import re
from datetime import date, datetime, timezone

from app.services import live_data
from app.services.salary_benchmarks import RANGE_ESTIMATED, RANGE_MEASURED, country_pay_index
from app.services.seed_data import _role_base_salary, _seeded_random, _stable_hash
from app.services.us_wages import us_wage_for_role
from app.utils.taxonomy import COUNTRIES

# The date the base salary table is anchored to; growth compounds from here.
SALARY_BASE_DATE = date(2025, 7, 1)
MAX_YEARS_AHEAD = 10

_HOT_RE = re.compile(
    r"\b(ai|ml|llm|sre)\b|machine learning|deep learning|data scientist|data engineer|"
    r"cloud|cyber|security|devops|blockchain|architect|robotics|prompt"
)
_STRONG_RE = re.compile(r"software|developer|engineer|product|nurse|analyst|doctor|physician|manager")
_COOLING_RE = re.compile(
    r"data entry|cashier|telemarket|bookkeep|proofread|clerk|operator|customer support|call cent|typist"
)
# Work that is priced locally (not on a global talent market): the pay gap between
# countries is smaller than for software roles, so the country factor is softened.
_LOCAL_RE = re.compile(
    r"teacher|nurse|accountant|auditor|civil|mechanical|electrical|hr generalist|recruiter|"
    r"sales|account manager|customer|cashier|clerk|operator|supply chain|operations|"
    r"graphic|content writer|social media|marketing|bookkeep|proofread|typist"
)


_REMOTE_FRIENDLY_RE = re.compile(
    r"software|developer|data|machine learning|\bai\b|scientist|analyst|designer|writer|marketing|seo|"
    r"product|devops|cloud|security|\bux\b|\bui\b|content|social media|consultant|engineer"
)
_ON_SITE_RE = re.compile(r"civil|mechanical|electrical|nurse|teacher|operator|clerk|cashier")


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def today_utc() -> date:
    return datetime.now(timezone.utc).date()


def role_yearly_growth(role: str) -> float:
    """Yearly pay growth for a kind of work (as a fraction, e.g. 0.045 = 4.5%/yr).

    Calibrated to what has actually been measured: US software-developer pay grew
    about 2-3% a year recently (BLS $133,080 -> $135,980, May 2024 -> May 2025;
    Levels.fyi +2.6% in 2025), with AI / cloud / data roles running ahead and
    routine, automatable work lagging."""
    key = role.lower().strip()
    if _COOLING_RE.search(key):
        growth = 0.008
    elif _HOT_RE.search(key):
        growth = 0.045
    elif _STRONG_RE.search(key):
        growth = 0.030
    else:
        growth = 0.025
    jitter = _seeded_random("role-growth", key).uniform(-0.003, 0.003)
    return max(0.0, growth + jitter)


def country_yearly_growth(code: str, cost_index: float) -> float:
    """Yearly nominal wage growth for a country (lower-cost economies grow faster)."""
    jitter = _seeded_random("country-growth", code).uniform(-0.008, 0.008)
    return max(0.0, 0.005 + (1 - cost_index) * 0.045 + jitter)


def trend_label(growth_fraction: float) -> str:
    if growth_fraction >= 0.035:
        return "Rising"
    if growth_fraction < 0.02:
        return "Cooling"
    return "Stable"


def market_salary_points(
    role: str, years_ahead: int = 0, as_of: date | None = None, use_live: bool = True, blend_jobs: bool = True
) -> list[dict]:
    """Per-country salary / remote share / demand for a role, as of `as_of`
    (default: today) and optionally projected `years_ahead` years into the future.

    `use_live` blends in real-world numbers (World Bank wage growth, Adzuna salaries
    and job counts). Live figures describe *today*, so history views pass False."""
    years_ahead = int(_clamp(int(years_ahead), 0, MAX_YEARS_AHEAD))
    today = as_of or today_utc()
    elapsed_years = max(0.0, (today - SALARY_BASE_DATE).days / 365.25)
    month_index = today.year * 12 + today.month

    role_key = role.lower().strip()
    # The US figure is real, official data (BLS OEWS) wherever a job title maps to an official
    # occupation; otherwise it falls back to the built-in estimate and is labelled as one.
    us_wage = us_wage_for_role(role)
    base = us_wage["median_annual_usd"] if us_wage else _role_base_salary(role)
    role_growth = role_yearly_growth(role)
    role_momentum = role_growth - 0.025  # how much hotter/colder than an average role
    local_work = bool(_LOCAL_RE.search(role_key))

    live_adzuna = live_data.adzuna_market_for_role(role) if (use_live and blend_jobs) else {}

    points = []
    for c in COUNTRIES:
        code = c["code"]
        cost_index = c.get("cost_index", 0.5)

        # Same random stream as the original static model, so the starting
        # snapshot per country keeps the same character.
        rnd = _seeded_random("salary", role_key, code)
        rnd.uniform(0.85, 1.2)  # was a random pay factor; still drawn so the remote/demand estimates keep their values
        rnd.uniform(15, 75)  # was a random remote baseline; still drawn so nothing else shifts
        rnd.uniform(0.2, 1.0)  # was a random demand baseline; still drawn so nothing else shifts

        # Pay level relative to the US: measured (Stack Overflow 2025) where we have it,
        # a fitted estimate otherwise. See salary_benchmarks.py.
        pay_index, measured = country_pay_index(code, cost_index)
        if local_work:
            pay_index = pay_index ** 0.75

        if us_wage is None:
            measured = False  # even the US starting point is a rough estimate for this job title

        # Demand baseline: bigger, richer job markets post more openings, and hotter roles
        # are in higher demand. A transparent estimate with no random numbers; live labour-
        # market data nudges it below, and Adzuna job counts replace it when keys are set.
        demand_snapshot = _clamp(0.30 + 0.35 * min(pay_index, 1.0) ** 0.5 + 6 * role_momentum, 0.1, 0.85)

        # Remote share baseline: roles that can be done from a laptop are far more remote than
        # on-site work, and richer markets lean remote a bit more. Also an estimate (no random
        # numbers); it creeps up over time below.
        remote_snapshot = _clamp(
            (45.0 if (_REMOTE_FRIENDLY_RE.search(role_key) and not _ON_SITE_RE.search(role_key)) else 10.0)
            + 20.0 * min(pay_index, 1.0) ** 0.5 - 5.0,
            5.0, 80.0,
        )

        # Real wage growth from the World Bank when reachable, else the built-in estimate.
        live_wage = live_data.country_wage_growth(code) if use_live else None
        country_growth = live_wage if live_wage is not None else country_yearly_growth(code, cost_index)
        growth = 0.65 * role_growth + 0.35 * country_growth
        phase = (_stable_hash(f"{role_key}|{code}") % 628) / 100  # 0 .. 6.28

        # Exchange-rate effect: what the local currency is worth in dollars now (or on
        # that past date) compared with the survey date. Not forecast into the future.
        fx = live_data.fx_value_factor(code, on=None if today >= today_utc() else today) if use_live else None
        fx_factor = fx if fx is not None else 1.0

        # No random wiggle here on purpose: real salaries do not jump around from day to
        # day. The figure moves as real wage growth compounds and the currency market moves.
        salary_today = base * pay_index * (1 + growth) ** elapsed_years * fx_factor

        # Hiring has a real yearly rhythm (busiest around February, quietest in the summer and
        # at year end). Using the day of the month too makes it move smoothly with the calendar.
        month_frac = today.month + (today.day - 1) / 30.0
        seasonal = 0.04 * math.cos(2 * math.pi * (month_frac - 2.0) / 12)
        labor = live_data.labor_market_tilt(code) if use_live else None
        demand_today = _clamp(
            demand_snapshot + seasonal + (labor or 0.0) + role_momentum * elapsed_years * 2,
            0.05, 1.0,
        )

        # Live job-board numbers (Adzuna, needs keys): pull the model halfway toward reality.
        source = "live-growth" if (live_wage is not None or fx is not None or labor is not None) else "model"
        confidence = "medium" if measured else "low"
        if code == "US" and us_wage and us_wage["statistic"] == "median":
            confidence = "high" if us_wage["match"] in ("exact", "title") else "medium"
        adz = live_adzuna.get(code)
        if adz:
            if adz.get("salary_usd"):
                salary_today = 0.5 * salary_today + 0.5 * adz["salary_usd"]
                source = "live"
                confidence = "high"
            if adz.get("jobs"):
                demand_today = 0.5 * demand_today + 0.5 * live_data.demand_from_job_count(adz["jobs"])
                source = "live"

        salary_future = salary_today * (1 + growth) ** years_ahead
        demand_future = _clamp(demand_today + role_momentum * years_ahead * 2, 0.05, 1.0)

        # Remote work keeps creeping up over time.
        remote_today = min(90.0, remote_snapshot + 1.2 * elapsed_years)
        remote_future = min(90.0, remote_today + 1.2 * years_ahead)

        spread = RANGE_MEASURED if (measured or confidence == "high") else RANGE_ESTIMATED
        if us_wage is None:
            basis = "Rough estimate: no official wage statistic matches this job title"
        elif code == "US":
            basis = (
                f"Official US wage statistic: BLS OEWS {us_wage['vintage']} {us_wage['statistic']} for "
                f"'{us_wage['occupation']}' ({us_wage['match']} match), grown to today"
            )
        else:
            basis = (
                "Live job-board data blended with 2025 survey benchmarks" if confidence == "high"
                else "US official wage scaled by the 2025 developer-survey pay ratio, with wage growth and today's exchange rate" if (measured and fx is not None)
                else "US official wage scaled by the 2025 developer-survey pay ratio, grown to today" if measured
                else "Rough estimate (no survey data for this country)"
            )

        points.append({
            "country": c["country"],
            "country_code": code,
            "lat": float(c["lat"]),
            "lon": float(c["lon"]),
            "median_salary_usd": max(0.0, round(salary_future, -1)),
            "current_salary_usd": max(0.0, round(salary_today, -1)),
            "growth_pct_yearly": round(growth * 100, 1),
            "change_vs_today_pct": round(((1 + growth) ** years_ahead - 1) * 100, 1),
            "trend": trend_label(growth),
            "remote_share_pct": round(remote_future, 1),
            "demand_index": round(demand_future, 2),
            "source": source,  # "model" | "live-growth" | "live"
            "salary_low_usd": max(0.0, round(salary_future * (1 - spread), -2)),
            "salary_high_usd": max(0.0, round(salary_future * (1 + spread), -2)),
            "confidence": confidence,  # high (live data) | medium (survey) | low (estimate)
            "basis": basis,
            "fx_change_pct": round((fx_factor - 1) * 100, 1),
        })
    return points


def salary_trend_series(role: str, country_code: str | None = None, months_back: int = 12, years_ahead: int = 10) -> list[dict]:
    """Salary over time for the trend graph: the last `months_back` months, today,
    then yearly projections for the next `years_ahead` years (default 10, the model's maximum).
    `country_code=None` gives the global median."""
    today = today_utc()

    def pick(points: list[dict], key: str = "median_salary_usd") -> float:
        if country_code:
            match = next((p for p in points if p["country_code"] == country_code), None)
            return match[key] if match else 0.0
        values = sorted(p[key] for p in points)
        return values[len(values) // 2]

    series: list[dict] = []
    for i in range(months_back, 0, -1):
        m, y = today.month - i, today.year
        while m <= 0:
            m += 12
            y -= 1
        pts = market_salary_points(role, 0, as_of=date(y, m, 1), use_live=True, blend_jobs=False)
        series.append({"label": f"{y}-{m:02d}", "salary_usd": pick(pts), "kind": "past"})

    current = market_salary_points(role, 0, as_of=today)
    series.append({"label": "Today", "salary_usd": pick(current), "kind": "today"})

    for yr in range(1, max(0, min(years_ahead, MAX_YEARS_AHEAD)) + 1):
        fut = market_salary_points(role, yr, as_of=today)
        series.append({"label": f"{today.year + yr}", "salary_usd": pick(fut), "kind": "projected"})
    return series
