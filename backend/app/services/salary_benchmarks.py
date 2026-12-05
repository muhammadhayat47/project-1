"""
Real-world salary benchmarks used to calibrate the Salary Map.

Why this exists
---------------
The map used to scale a US salary by a hand-picked "cost index" and then multiply it
by a random 0.85-1.2 factor. Checked against published data that was clearly off
(India roughly 2x too high, Switzerland above the US, the whole developer market
too flat-topped). Now each country's pay level comes from measured data where we
have it, and from a documented estimate where we do not.

Source for the measured countries
---------------------------------
Stack Overflow Developer Survey 2025 (survey ran 29 May - 23 Jun 2025): median
annual pay in USD of professional developers who are employees. Medians below are
the published figures as computed by Second Talent from the public response data
(https://www.secondtalent.com/resources/countries-with-highest-software-engineer-salaries/)
and, for Japan / China / India, from the same article's FAQ. Cross-checked against
US BLS (software developers median wage $135,980, May 2025) and Levels.fyi.

Honest limits
-------------
  * Survey respondents skew toward internationally connected, tech-focused
    developers, so they run above the true national median in poorer countries.
  * Singapore (n=47) and Israel (n=141) are small samples.
  * Countries not in the table use `cost_index ** 1.6`, a power law fitted to the
    measured countries (it reproduces India and China well). Treat those as rough
    (confidence "low") - the API reports a wider typical range for them.
  * One software-developer ratio is applied to every role, softened for
    locally-priced work (teachers, nurses, accountants...) where the gap between
    countries is genuinely smaller. That softening is an assumption, not a measurement.
"""
from __future__ import annotations

US_SOFTWARE_MEDIAN_USD = 154_765

# Median annual pay of professional developers, USD (Stack Overflow 2025).
SOFTWARE_MEDIAN_USD_2025: dict[str, int] = {
    "US": 154_765,
    "CH": 142_592,
    "IL": 141_188,
    "IE": 116_015,
    "SG": 105_451,  # small sample (n=47)
    "DK": 100_933,
    "AU": 100_765,
    "GB": 95_299,
    "CA": 91_198,
    "NO": 88_945,
    "DE": 83_531,
    "NZ": 83_426,
    "NL": 81_210,
    "JP": 58_725,
    "CN": 41_786,
    "IN": 19_180,
    # France: only back-end developers are published ($71,929 vs $175,000 in the US),
    # so scale the US median by that back-end ratio.
    "FR": round(154_765 * 71_929 / 175_000),
}

FALLBACK_EXPONENT = 1.6

# Typical "middle half" band around the median (the 25th-75th percentile spread in the
# survey is about +/-25% for most countries) and a wider one where we are estimating.
RANGE_MEASURED = 0.25
RANGE_ESTIMATED = 0.40


def country_pay_index(code: str, cost_index: float) -> tuple[float, bool]:
    """(pay level relative to the US = 1.0, whether it is based on measured data)."""
    measured = SOFTWARE_MEDIAN_USD_2025.get(code)
    if measured:
        return measured / US_SOFTWARE_MEDIAN_USD, True
    return max(0.02, cost_index) ** FALLBACK_EXPONENT, False
