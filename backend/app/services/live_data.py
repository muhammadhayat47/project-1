"""
Live market data that keeps the salary map in step with the real world.

Two real sources, both free:

  * World Bank Open Data  (no API key needed)
      Latest inflation and GDP-per-capita growth for every country. From these we
      estimate how fast wages are really rising in each country right now.
  * Adzuna Jobs API       (optional: ADZUNA_APP_ID / ADZUNA_APP_KEY in backend/.env)
      The average advertised salary and the number of open jobs for a role in each
      country it covers, converted to USD with live exchange rates (Frankfurter,
      also free and keyless).

Design rules:
  * Never raise. If a source is down, blocked or slow, the salary map silently
    falls back to the built-in market model - the page keeps working.
  * Everything is cached (World Bank 12h, Adzuna 24h, exchange rates 6h), so we
    stay far below the free-tier request limits and responses stay fast.
  * After a failure we wait 15 minutes before trying again, so an offline laptop
    doesn't pay a network timeout on every request.
  * Set LIVE_DATA_ENABLED=false in backend/.env to switch live data off entirely.
"""
from __future__ import annotations

import logging
import math
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Any

import requests

from app.config import get_settings

logger = logging.getLogger("careernova.live")
settings = get_settings()

WORLD_BANK_URL = "https://api.worldbank.org/v2/country/all/indicator/{indicator}"
INFLATION = "FP.CPI.TOTL.ZG"  # consumer price inflation, annual %
GDP_PC_GROWTH = "NY.GDP.PCAP.KD.ZG"  # GDP per capita growth, annual %
UNEMPLOYMENT = "SL.UEM.TOTL.ZS"  # unemployment rate, % of labour force (ILO estimate)
ADZUNA_BASE = "https://api.adzuna.com/v1/api/jobs"
FX_URL = "https://api.frankfurter.app/latest"

WORLD_BANK_TTL = 12 * 3600
ADZUNA_TTL = 24 * 3600
FX_TTL = 6 * 3600
RETRY_AFTER_FAILURE = 15 * 60
HTTP_TIMEOUT = 6  # seconds per request

# Countries Adzuna covers (ISO code -> the currency its salaries are quoted in).
ADZUNA_CURRENCY: dict[str, str] = {
    "GB": "GBP", "US": "USD", "AT": "EUR", "AU": "AUD", "BE": "EUR", "BR": "BRL",
    "CA": "CAD", "CH": "CHF", "DE": "EUR", "ES": "EUR", "FR": "EUR", "IN": "INR",
    "IT": "EUR", "MX": "MXN", "NL": "EUR", "NZ": "NZD", "PL": "PLN", "SG": "SGD",
    "ZA": "ZAR",
}

_cache: dict[str, dict[str, Any]] = {}
_lock = threading.Lock()


def clear_cache() -> None:
    with _lock:
        _cache.clear()


def _enabled() -> bool:
    return bool(settings.LIVE_DATA_ENABLED)


def _cached(key: str, ttl: int, fetch: Callable[[], Any]) -> Any:
    """Return a cached value, refreshing it when it has expired. If the refresh
    fails, keep serving the last good value (or None) and retry later."""
    now = time.time()
    with _lock:
        entry = _cache.get(key)
        if entry and entry["expires"] > now:
            return entry["value"]
    stale = entry["value"] if entry else None
    stale_fetched_at = entry["fetched_at"] if entry else None
    try:
        value = fetch()
    except Exception as exc:  # network down, bad key, unexpected JSON ... all the same to us
        logger.warning("Live data fetch failed for %s: %s", key, exc)
        with _lock:
            _cache[key] = {"value": stale, "expires": now + RETRY_AFTER_FAILURE, "fetched_at": stale_fetched_at}
        return stale
    with _lock:
        _cache[key] = {"value": value, "expires": now + ttl, "fetched_at": now}
    return value


def last_refresh_iso() -> str | None:
    """When live data was last successfully fetched (UTC, ISO format)."""
    with _lock:
        stamps = [e["fetched_at"] for e in _cache.values() if e.get("fetched_at") and e.get("value")]
    if not stamps:
        return None
    return datetime.fromtimestamp(max(stamps), tz=timezone.utc).isoformat(timespec="seconds")


# ---- World Bank: real wage-growth signal for every country ------------------
def _fetch_world_bank(indicator: str) -> dict[str, float]:
    resp = requests.get(
        WORLD_BANK_URL.format(indicator=indicator),
        params={"format": "json", "per_page": 1000, "mrnev": 1},  # mrnev=1: latest non-empty value per country
        timeout=HTTP_TIMEOUT,
    )
    resp.raise_for_status()
    payload = resp.json()
    rows = payload[1] if isinstance(payload, list) and len(payload) > 1 else []
    values: dict[str, float] = {}
    for row in rows or []:
        code = (row.get("country") or {}).get("id")
        value = row.get("value")
        if code and value is not None:
            values[code] = float(value)
    if not values:
        raise ValueError(f"World Bank returned no data for {indicator}")
    return values


def _world_bank(indicator: str) -> dict[str, float]:
    return _cached(f"wb:{indicator}", WORLD_BANK_TTL, lambda: _fetch_world_bank(indicator)) or {}


def country_wage_growth(code: str) -> float | None:
    """Estimated yearly wage growth (as a fraction, 0.05 = 5%) from live World Bank
    data, or None when live data is off / unavailable for that country.

    wage growth ~ 0.7 x inflation (capped, since extreme inflation is mostly currency
    loss rather than pay in USD terms) + 50% of real GDP-per-capita growth. Pay
    rarely keeps up fully with prices, hence the 0.7."""
    if not _enabled():
        return None
    inflation = _world_bank(INFLATION).get(code)
    if inflation is None:
        return None
    gdp_growth = _world_bank(GDP_PC_GROWTH).get(code)
    if gdp_growth is None:
        gdp_growth = 2.0  # typical long-run figure when a country has no recent reading
    pct = 0.7 * min(max(inflation, 0.0), 6.0) + 0.5 * gdp_growth
    return max(0.005, min(0.12, pct / 100))


# ---- Adzuna: real advertised salaries and job counts -------------------------
def labor_market_tilt(code: str) -> float | None:
    """How tight the country's labour market is right now, as a nudge to the demand index
    (+0.10 = noticeably more hiring demand than usual). Uses the latest World Bank
    unemployment rate and GDP-per-capita growth: low unemployment and a growing economy
    mean employers are competing for people. None when live data is off / unavailable."""
    if not _enabled():
        return None
    unemployment = _world_bank(UNEMPLOYMENT).get(code)
    if unemployment is None:
        return None
    gdp_growth = _world_bank(GDP_PC_GROWTH).get(code)
    if gdp_growth is None:
        gdp_growth = 2.0
    tilt = 0.015 * (6.0 - unemployment) + 0.02 * (gdp_growth - 2.0)
    return max(-0.15, min(0.15, tilt))


def _fetch_fx() -> dict[str, float]:
    resp = requests.get(FX_URL, params={"from": "USD"}, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    rates = resp.json().get("rates") or {}
    if not rates:
        raise ValueError("no exchange rates returned")
    rates["USD"] = 1.0
    return {k: float(v) for k, v in rates.items()}


def _fx() -> dict[str, float]:
    return _cached("fx", FX_TTL, _fetch_fx) or {}


# ---- Exchange-rate effect: the market moves salaries (in USD) every day ------------
# The survey pay we calibrate to was converted to USD at the 25 June 2025 rates. A
# salary paid in euros, yen or rupees is worth a different number of dollars today, so
# the USD figure moves with the currency market even if the local pay has not changed.
FX_BASELINE_DATE = "2025-06-25"
FX_HISTORY_URL = "https://api.frankfurter.app/{date}"
FX_BASELINE_TTL = 7 * 24 * 3600
FX_SERIES_TTL = 12 * 3600

# Currency of each country on the map. Frankfurter (ECB) covers ~30 currencies; for the
# rest we simply apply no currency adjustment rather than guess.
COUNTRY_CURRENCY: dict[str, str] = {
    "US": "USD", "CA": "CAD", "MX": "MXN", "BR": "BRL",
    "GB": "GBP", "CH": "CHF", "SE": "SEK", "NO": "NOK", "DK": "DKK", "PL": "PLN",
    "RO": "RON", "CZ": "CZK", "TR": "TRY",
    "DE": "EUR", "FR": "EUR", "NL": "EUR", "IE": "EUR", "BE": "EUR", "AT": "EUR",
    "ES": "EUR", "IT": "EUR", "PT": "EUR", "GR": "EUR", "FI": "EUR",
    "IL": "ILS", "AE": "AED", "SA": "SAR", "QA": "QAR", "BH": "BHD",
    "LU": "EUR", "EE": "EUR", "HU": "HUF", "HK": "HKD",
    "IN": "INR", "CN": "CNY", "JP": "JPY", "KR": "KRW", "SG": "SGD", "MY": "MYR",
    "ID": "IDR", "TH": "THB", "PH": "PHP", "AU": "AUD", "NZ": "NZD", "ZA": "ZAR",
}
PEGGED_TO_USD = {"AED", "SAR", "QAR", "BHD"}  # fixed to the dollar: no currency effect


def _parse_rates(resp: requests.Response) -> dict[str, float]:
    resp.raise_for_status()
    rates = resp.json().get("rates") or {}
    if not rates:
        raise ValueError("no exchange rates returned")
    out = {k: float(v) for k, v in rates.items()}
    out["USD"] = 1.0
    return out


def _fx_baseline() -> dict[str, float]:
    return _cached(
        "fx-baseline", FX_BASELINE_TTL,
        lambda: _parse_rates(requests.get(FX_HISTORY_URL.format(date=FX_BASELINE_DATE), params={"from": "USD"}, timeout=HTTP_TIMEOUT)),
    ) or {}


def _fetch_fx_series() -> dict[str, dict[str, float]]:
    resp = requests.get(FX_HISTORY_URL.format(date=f"{FX_BASELINE_DATE}.."), params={"from": "USD"}, timeout=HTTP_TIMEOUT + 6)
    resp.raise_for_status()
    days = resp.json().get("rates") or {}
    if not days:
        raise ValueError("no exchange-rate history returned")
    return {d: {k: float(v) for k, v in day.items()} for d, day in days.items()}


def fx_value_factor(code: str, on: Any = None) -> float | None:
    """How much the USD value of a local-currency salary has changed since the survey
    baseline (1.05 = worth 5% more dollars). `on` is a date for a past month, or None
    for today. Returns None when live data is off or the currency is not covered."""
    if not _enabled():
        return None
    currency = COUNTRY_CURRENCY.get(code)
    if not currency:
        return None
    if currency == "USD" or currency in PEGGED_TO_USD:
        return 1.0
    baseline = _fx_baseline().get(currency)
    if not baseline:
        return None
    if on is None:
        current = _fx().get(currency)
    else:
        if on.isoformat() <= FX_BASELINE_DATE:
            return 1.0
        series = _cached("fx-series", FX_SERIES_TTL, _fetch_fx_series) or {}
        days = sorted(d for d in series if d <= on.isoformat())
        current = series[days[-1]].get(currency) if days else None
    if not current:
        return None
    return max(0.6, min(1.5, baseline / current))  # local per USD: a lower rate = stronger currency


def _fetch_adzuna_stats(role: str, code: str) -> dict[str, Any]:
    resp = requests.get(
        f"{ADZUNA_BASE}/{code.lower()}/search/1",
        params={
            "app_id": settings.ADZUNA_APP_ID,
            "app_key": settings.ADZUNA_APP_KEY,
            "what": role,
            "results_per_page": 1,  # we only want the summary numbers, not the listings
            "content-type": "application/json",
        },
        timeout=HTTP_TIMEOUT,
    )
    resp.raise_for_status()
    data = resp.json()
    mean = data.get("mean")
    return {"mean": float(mean) if mean else None, "count": int(data.get("count") or 0)}


def adzuna_market(role: str, code: str) -> dict[str, Any] | None:
    """Live {"salary_usd": float | None, "jobs": int} for a role in one country,
    or None when unavailable (live data off, no keys, unsupported country, failure)."""
    if not (_enabled() and settings.live_jobs_enabled):
        return None
    currency = ADZUNA_CURRENCY.get(code)
    if not currency:
        return None
    stats = _cached(f"adz:{role.lower().strip()}:{code}", ADZUNA_TTL, lambda: _fetch_adzuna_stats(role, code))
    if not stats:
        return None

    salary_usd = None
    rate = _fx().get(currency)
    if stats.get("mean") and rate:
        candidate = stats["mean"] / rate
        if 5_000 <= candidate <= 500_000:  # reject obviously broken figures
            salary_usd = candidate
    return {"salary_usd": salary_usd, "jobs": stats.get("count", 0)}


def adzuna_market_for_role(role: str) -> dict[str, dict[str, Any]]:
    """Live Adzuna numbers for every supported country, fetched in parallel
    (and cached, so only the first look at a role pays the network cost)."""
    if not (_enabled() and settings.live_jobs_enabled):
        return {}
    codes = list(ADZUNA_CURRENCY)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda c: adzuna_market(role, c), codes))
    return {code: res for code, res in zip(codes, results) if res}


def demand_from_job_count(jobs: int) -> float:
    """Map a live open-jobs count onto the 0-1 demand index (10,000 jobs = 1.0)."""
    return max(0.05, min(1.0, math.log10(max(jobs, 0) + 1) / 4))


# ---- Hiring forecast: live market tilt ---------------------------------------
def _location_code(location: str) -> str | None:
    """Match a free-text location ("Germany", "de") to a supported country code."""
    from app.utils.taxonomy import COUNTRIES

    key = (location or "").strip().lower()
    for c in COUNTRIES:
        if key in (c["country"].lower(), c["code"].lower()):
            return c["code"]
    return None


def hiring_market_tilt(role: str, location: str = "Global") -> dict[str, Any]:
    """How much the live job market is running above (+) or below (-) normal for a
    role/location, as a fraction (0.05 = hiring is 5% hotter than the model says).

    Source order: Adzuna live job counts (needs keys) -> World Bank GDP-per-capita
    growth (keyless) -> no adjustment. Never raises; on any failure the forecast
    simply runs on the built-in model."""
    neutral: dict[str, Any] = {"tilt": 0.0, "source": "model", "detail": None}
    if not _enabled():
        return neutral
    try:
        code = _location_code(location)

        if settings.live_jobs_enabled:
            if code:
                market = adzuna_market(role, code)
                demands = [demand_from_job_count(market["jobs"])] if market and market.get("jobs") else []
            else:
                markets = adzuna_market_for_role(role)
                demands = [demand_from_job_count(m["jobs"]) for m in markets.values() if m.get("jobs")]
            if demands:
                demand = sum(demands) / len(demands)
                tilt = max(-0.12, min(0.12, (demand - 0.5) * 0.30))
                return {"tilt": tilt, "source": "live-jobs",
                        "detail": f"Live job-board demand index {demand:.2f} (Adzuna)"}

        # "1W" is the World Bank's id for the world aggregate.
        area_code = code or "1W"
        gdp_growth = _world_bank(GDP_PC_GROWTH).get(area_code)
        unemployment = _world_bank(UNEMPLOYMENT).get(area_code)
        if gdp_growth is not None or unemployment is not None:
            g = gdp_growth if gdp_growth is not None else 2.0  # 2% growth = neutral
            u = unemployment if unemployment is not None else 6.0  # 6% unemployment = neutral
            # Lower unemployment and faster growth mean employers are competing for people.
            tilt = max(-0.08, min(0.08, 0.012 * (g - 2.0) + 0.012 * (6.0 - u)))
            area = location if code else "the world"
            facts = []
            if unemployment is not None:
                facts.append(f"unemployment {unemployment:.1f}%")
            if gdp_growth is not None:
                facts.append(f"GDP-per-capita growth {gdp_growth:.1f}%")
            return {"tilt": tilt, "source": "live-macro",
                    "detail": f"Latest World Bank figures for {area}: {', '.join(facts)} (a neutral market is about 6% and 2%)"}
    except Exception as exc:  # noqa: BLE001 - live data must never break the forecast
        logger.warning("hiring_market_tilt failed: %s", exc)
    return neutral
