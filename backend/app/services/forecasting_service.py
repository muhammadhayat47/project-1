"""
Predictive Hiring Analytics module.

Implements the "time-series ML model to predict company hiring trends"
objective from the proposal: trend extraction via linear regression plus a
12-month seasonal profile (a lightweight, dependency-free stand-in for
Prophet that needs nothing beyond numpy/scikit-learn, which is why it can
run anywhere without a heavy install). Swap in `prophet` or `statsmodels`
here later without touching the API layer if you want a heavier model.

Live behaviour:
  * The 24-month history is tied to real calendar months, so it rolls forward
    on its own as months pass (see `seed_data.hiring_history_for_role`).
  * `live_data.hiring_market_tilt` nudges the recent months (and so the whole
    forecast) up or down using live market data when it is reachable
    (Adzuna job counts if keys are set, otherwise World Bank GDP growth).
  * A month-to-date pulse tracks how the current month is pacing against the
    forecast and changes day by day.
"""
from __future__ import annotations

import calendar
import logging
from datetime import date, datetime, timedelta, timezone

import numpy as np
from sklearn.linear_model import LinearRegression

from app.config import get_settings
from app.services import live_data
from app.services.seed_data import _seeded_random, hiring_history_for_role, top_hiring_companies_for_role

settings = get_settings()
log = logging.getLogger(__name__)

PERIOD = 12
WEEKS_PER_MONTH = 4.345
BOARDS = "Remotive, RemoteOK and Arbeitnow"


def _month_labels(n_back: int, n_forward: int, today: date) -> tuple[list[str], list[str]]:
    today = today.replace(day=1)
    history_labels = []
    for i in range(n_back, 0, -1):
        m = today.month - i
        y = today.year
        while m <= 0:
            m += 12
            y -= 1
        history_labels.append(f"{y}-{m:02d}")
    forecast_labels = []
    m, y = today.month, today.year
    for i in range(n_forward):
        mm = m + i
        yy = y
        while mm > 12:
            mm -= 12
            yy += 1
        forecast_labels.append(f"{yy}-{mm:02d}")
    return history_labels, forecast_labels


def _demo_forecast(role: str, location: str = "Global", horizon: int = 6) -> dict:
    """Simulated 24-month history. Used only when DEMO_DATA_ENABLED is on (offline demos, tests)."""
    today = datetime.now(timezone.utc).date()
    history = np.array(hiring_history_for_role(role, location, as_of=today))
    n = len(history)

    # Live market adjustment: ramps in over the last 6 months so the trend the
    # model fits reflects what the market is doing right now.
    signal = live_data.hiring_market_tilt(role, location)
    tilt = float(signal["tilt"])
    if tilt:
        ramp = np.clip((np.arange(n) - (n - 7)) / 6.0, 0.0, 1.0)
        history = history * (1 + tilt * ramp)

    t = np.arange(n).reshape(-1, 1)

    lr = LinearRegression().fit(t, history)
    trend_pred = lr.predict(t)
    detrended = history - trend_pred

    seasonal_profile = np.array([
        detrended[i::PERIOD].mean() if len(detrended[i::PERIOD]) else 0.0
        for i in range(PERIOD)
    ])
    seasonal_profile -= seasonal_profile.mean()

    reconstructed = trend_pred + np.tile(seasonal_profile, n // PERIOD + 1)[:n]
    resid_std = float((history - reconstructed).std())

    future_t = np.arange(n, n + horizon).reshape(-1, 1)
    future_trend = lr.predict(future_t)
    future_seasonal = np.array([seasonal_profile[(n + i) % PERIOD] for i in range(horizon)])
    point = np.clip(future_trend + future_seasonal, 0, None)
    lower = np.clip(point - 1.28 * resid_std, 0, None)
    upper = point + 1.28 * resid_std

    slope = float(lr.coef_[0])
    base_level = max(float(history[-6:].mean()), 1.0)
    growth_rate_pct = round((slope / base_level) * 100, 2)

    if growth_rate_pct > 1.5:
        momentum = "Accelerating"
    elif growth_rate_pct < -1.0:
        momentum = "Cooling"
    else:
        momentum = "Stable"

    hist_labels, fwd_labels = _month_labels(n, horizon, today)

    # Month-to-date pulse: how far through this month we are, and whether
    # postings are running ahead of or behind the forecast for the month.
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    elapsed = today.day / days_in_month
    pace = _seeded_random("pace", role.lower(), location.lower(), today.isoformat()).uniform(-0.08, 0.08)
    expected_full = float(point[0])
    month_to_date = {
        "period": fwd_labels[0],
        "month_progress_pct": round(elapsed * 100, 1),
        "posted_so_far": round(expected_full * elapsed * (1 + pace), 1),
        "expected_full_month": round(expected_full, 1),
        "pace_vs_forecast_pct": round(pace * 100, 1),
    }

    # Top hiring companies: real ones from the live job feeds when we can reach them (each links
    # to a real posting), otherwise clearly-labelled sample names that are not clickable.
    live_companies = None
    try:
        from app.services import job_service

        live_companies = job_service.live_top_companies(role, location)
    except Exception:  # noqa: BLE001 - the live list is a bonus; never break the forecast
        live_companies = None
    if live_companies:
        top_companies = [{**c, "hiring_trend_pct": None, "is_real": True} for c in live_companies]
        companies_source = "live"
        data_note = (
            "The top-companies list is real: companies with open vacancies right now on Remotive, RemoteOK and "
            "Arbeitnow. The posting history chart is still simulated, and live market signals only adjust the forecast slightly."
        )
    else:
        top_companies = [
            {**c, "is_real": False} for c in top_hiring_companies_for_role(role, location, as_of=today)
        ]
        companies_source = "sample"
        data_note = (
            "Demo data: the hiring history and the sample company names are simulated (no live vacancies were found "
            "for this role and place). Live market signals only adjust the forecast slightly."
        )

    return {
        "role": role,
        "location": location,
        "as_of": today.isoformat(),
        "data_source": signal["source"],  # "model" | "live-macro" | "live-jobs"
        # The 24-month history comes from seed_data (simulated), and live signals only
        # nudge it, so the UI should always say the series is a demo.
        "history_is_simulated": True,
        "data_note": data_note,
        "market_signal_pct": round(tilt * 100, 1),
        "market_signal_note": signal["detail"],
        "last_live_refresh": live_data.last_refresh_iso(),
        "month_to_date": month_to_date,
        "history": [
            {"period": lbl, "value": round(float(v), 1), "lower": round(float(v), 1), "upper": round(float(v), 1)}
            for lbl, v in zip(hist_labels, history)
        ],
        "forecast": [
            {"period": lbl, "value": round(float(p), 1), "lower": round(float(lo), 1), "upper": round(float(hi), 1)}
            for lbl, p, lo, hi in zip(fwd_labels, point, lower, upper)
        ],
        "monthly_growth_rate_pct": growth_rate_pct,
        "hiring_momentum": momentum,
        "top_hiring_companies": top_companies,
        "top_companies_source": companies_source,  # "live" (real vacancies) | "sample" (simulated names)
    }


# ---- Real data: weekly counts of recorded job postings --------------------------------------
def _week_dates(first_monday: date, count: int) -> list[str]:
    from app.services.posting_log import week_label

    return [week_label(first_monday + timedelta(weeks=i)) for i in range(count)]


def _real_result(role: str, location: str, today: date, **overrides) -> dict:
    """The response shape with no chart: the base for "not enough real data yet"."""
    result = {
        "role": role,
        "location": location,
        "as_of": today.isoformat(),
        "data_source": "recorded-postings",
        "history_is_simulated": False,
        "has_real_data": False,
        "period_unit": "week",
        "data_note": None,
        "market_signal_pct": 0.0,
        "market_signal_note": None,
        "last_live_refresh": live_data.last_refresh_iso(),
        "month_to_date": None,
        "history": [],
        "forecast": [],
        "monthly_growth_rate_pct": 0.0,
        "hiring_momentum": "Not enough data",
        "top_hiring_companies": [],
        "top_companies_source": "none",
        "records_stored": 0,
        "recording_since": None,
        "early_data": False,
        "suggested_roles": [],
    }
    result.update(overrides)
    return result


def _live_companies(role: str, location: str) -> tuple[list[dict], str]:
    try:
        from app.services import job_service

        rows = job_service.live_top_companies(role, location)
    except Exception:  # noqa: BLE001 - the company list is a bonus; never break the forecast
        rows = None
    if not rows:
        return [], "none"
    return [{**c, "hiring_trend_pct": None, "is_real": True} for c in rows], "live"


def _suggest_roles(db, today: date) -> list[dict]:
    """Roles whose real postings have built up the most, i.e. where a chart is available."""
    try:
        from app.services import posting_log
        from app.utils.taxonomy import JOB_TITLES

        return posting_log.suggest_roles(db, JOB_TITLES, today)
    except Exception:  # noqa: BLE001 - suggestions are a bonus
        log.warning("Could not work out suggested roles", exc_info=True)
        return []


def _real_forecast(role: str, location: str, horizon: int, db) -> dict:
    """Hiring trend from REAL postings: every posting seen on the live job boards is recorded in the
    database, then counted per week. No simulated numbers anywhere; when there is not enough real
    data yet, the answer says so instead of drawing a chart."""
    from app.services import job_service, posting_log

    today = posting_log.today_utc()
    try:
        posting_log.record_postings(db, job_service._open_pool())
    except Exception:  # noqa: BLE001 - recording is a bonus; never break the page
        log.warning("Recording job postings failed", exc_info=True)
    history = posting_log.weekly_history(db, role, location, today)
    companies, companies_source = _live_companies(role, location)
    since = history["recording_since"]
    meta = {
        "top_hiring_companies": companies,
        "top_companies_source": companies_source,
        "records_stored": history["stored"],
        "recording_since": since.isoformat() if since else None,
    }
    weeks, total = history["weeks"], history["total"]

    if len(weeks) < posting_log.MIN_WEEKS or total < posting_log.MIN_POSTINGS:
        suggestions = [
            s for s in _suggest_roles(db, today) if s["role"].lower() != role.lower()
        ]
        meta["suggested_roles"] = suggestions
        if len(weeks) >= posting_log.EARLY_MIN_WEEKS and total >= posting_log.EARLY_MIN_POSTINGS:
            # Not enough for a forecast, but there IS real data: draw it instead of an empty page.
            early_values = [count for _, count in weeks]
            labels = _week_dates(weeks[0][0], len(weeks))
            note = (
                f"Early data: {total} real {role} postings recorded over {len(weeks)} full weeks from {BOARDS}. "
                f"This is only the real counts so far. A forecast appears once there are at least {posting_log.MIN_WEEKS} "
                f"full weeks and {posting_log.MIN_POSTINGS} postings."
            )
            return _real_result(
                role, location, today,
                has_real_data=True, early_data=True, data_note=note,
                history=[{"period": lbl, "value": float(v), "lower": float(v), "upper": float(v)} for lbl, v in zip(labels, early_values)],
                **meta,
            )
        note = (
            f"Not enough real data yet for {role}: {total} matching postings over {len(weeks)} full week(s). "
            f"Real postings from {BOARDS} are recorded each time this page is used, and the chart appears once there "
            f"are at least {posting_log.EARLY_MIN_WEEKS} full weeks and {posting_log.EARLY_MIN_POSTINGS} postings (a "
            f"forecast needs {posting_log.MIN_WEEKS} weeks and {posting_log.MIN_POSTINGS} postings). These boards "
            f"mostly list remote, tech and business roles, so some roles may never reach that."
        )
        return _real_result(role, location, today, data_note=note, **meta)

    values = np.array([count for _, count in weeks], dtype=float)
    n = len(values)
    t = np.arange(n).reshape(-1, 1)
    lr = LinearRegression().fit(t, values)
    resid_std = float((values - lr.predict(t)).std())

    # The slider is in months; a few weeks of history cannot honestly be stretched far, so never
    # look further ahead than the history is long.
    ahead = max(1, min(int(round(horizon * WEEKS_PER_MONTH)), n))
    point = np.clip(lr.predict(np.arange(n, n + ahead).reshape(-1, 1)), 0, None)
    lower = np.clip(point - 1.28 * resid_std, 0, None)
    upper = point + 1.28 * resid_std

    base_level = max(float(values[-4:].mean()), 1.0)
    monthly_growth = round(float(lr.coef_[0]) / base_level * 100 * WEEKS_PER_MONTH, 2)
    momentum = "Accelerating" if monthly_growth > 1.5 else "Cooling" if monthly_growth < -1.0 else "Stable"

    first_monday = weeks[0][0]
    hist_labels = _week_dates(first_monday, n)
    fwd_labels = _week_dates(first_monday, n + ahead)[n:]
    note = (
        f"Real data: {total} job postings for this role recorded from {BOARDS}, counted by the week they were posted "
        f"({n} full weeks). These boards list only part of the market (mostly remote, tech and business roles), so read "
        f"this as a trend within that sample, not total hiring. The forecast is a straight-line trend over this short history."
    )
    return _real_result(
        role, location, today,
        has_real_data=True,
        data_note=note,
        history=[{"period": lbl, "value": float(v), "lower": float(v), "upper": float(v)} for lbl, v in zip(hist_labels, values)],
        forecast=[
            {"period": lbl, "value": round(float(p), 1), "lower": round(float(lo), 1), "upper": round(float(hi), 1)}
            for lbl, p, lo, hi in zip(fwd_labels, point, lower, upper)
        ],
        monthly_growth_rate_pct=monthly_growth,
        hiring_momentum=momentum,
        **meta,
    )


def forecast_hiring(role: str, location: str = "Global", horizon: int = 6, db=None) -> dict:
    """Hiring trend for a role. Real recorded postings by default; the simulated series only when
    DEMO_DATA_ENABLED is on. Without a database session there is nothing real to read, so the answer
    is "no data", never a simulated chart."""
    if settings.DEMO_DATA_ENABLED:
        return _demo_forecast(role, location, horizon)
    if db is None:
        return _real_result(role, location, datetime.now(timezone.utc).date(),
                            data_note="No database connection, so no recorded postings could be read.")
    return _real_forecast(role, location, horizon, db)
