"""Tests for the real US wage data (BLS OEWS, May 2025) that anchors the salary map."""
import pytest

from app.services import live_data, us_wages
from app.services.market_salary import SALARY_BASE_DATE, market_salary_points


def test_known_titles_map_to_official_occupations():
    sw = us_wages.us_wage_for_role("Software Engineer")
    assert sw["occupation"] == "Software developers" and sw["match"] == "exact"
    assert sw["median_annual_usd"] == 135_980  # BLS May 2025
    ds = us_wages.us_wage_for_role("Senior Data Scientist")  # seniority words are ignored
    assert ds["median_annual_usd"] == 120_230
    assert us_wages.us_wage_for_role("remote python software engineer")["occupation"] == "Software developers"


def test_published_medians_are_used_and_others_are_hourly_times_a_full_time_year():
    # Registered nurses: BLS publishes $97,550 directly
    assert us_wages.median_annual("Registered nurses") == (97_550, "median")
    assert us_wages.median_annual("Lawyers") == (159_670, "median")
    # Electricians: not in the published list, so it is $30.38 an hour x 2,080 hours
    assert us_wages.median_annual("Electricians") == (63_190, "median")


def test_school_year_jobs_now_use_the_published_median():
    wage = us_wages.us_wage_for_role("teacher")
    assert wage["statistic"] == "median"
    assert wage["median_annual_usd"] == 63_970  # elementary school teachers, BLS 2025 median


def test_closest_matches_are_labelled_closest():
    assert us_wages.us_wage_for_role("Data Analyst")["match"] == "closest"
    assert us_wages.us_wage_for_role("Frontend Developer")["occupation"] == "Web developers"


def test_unknown_titles_return_none_instead_of_a_made_up_number():
    assert us_wages.us_wage_for_role("Underwater Basket Weaver") is None
    assert us_wages.us_wage_for_role("manager") is None  # far too vague to pick an occupation
    assert us_wages.us_wage_for_role("") is None


def test_every_mapping_points_at_a_real_table_row():
    for role, (occupation, match) in us_wages.ROLE_TO_OEWS.items():
        assert occupation in us_wages.OEWS, role
        assert match in ("exact", "closest")


def test_all_stored_wages_are_sane():
    for title, (hourly, mean_annual) in us_wages.OEWS.items():
        assert 10_000 < mean_annual < 600_000, title
        if hourly:
            # a median hourly wage x 2,080 should be in the same ballpark as the mean annual wage
            assert 0.5 < (hourly * 2080) / mean_annual < 1.2, title


@pytest.fixture
def model_only(monkeypatch):
    monkeypatch.setattr(live_data, "_enabled", lambda: False)  # no network: official figure + growth only


def _us(role):
    return next(p for p in market_salary_points(role) if p["country_code"] == "US")


def test_us_salary_on_the_map_is_the_official_median_grown_from_may_2025(model_only):
    from datetime import datetime, timezone

    point = _us("Software Engineer")
    years = max(0.0, (datetime.now(timezone.utc).date() - SALARY_BASE_DATE).days / 365.25)
    # official 135,980 grown by at most ~6%/yr; never below the official figure
    assert 135_980 <= point["current_salary_usd"] <= 135_980 * (1.06 ** years) * 1.01
    assert point["confidence"] == "high"
    assert "BLS OEWS" in point["basis"]


def test_a_closest_match_is_only_medium_confidence(model_only):
    assert _us("Data Analyst")["confidence"] == "medium"


def test_title_with_no_official_data_is_marked_a_rough_estimate(model_only):
    points = market_salary_points("Underwater Basket Weaver")
    assert all(p["confidence"] == "low" for p in points)
    assert all("Rough estimate" in p["basis"] for p in points)


def test_salary_map_reports_the_official_benchmark(client):
    body = client.get("/api/salary/map", params={"role": "Registered Nurse"}).json()
    assert body["us_benchmark"]["occupation"] == "Registered nurses"
    assert body["us_benchmark"]["vintage"] == "May 2025"
    nothing = client.get("/api/salary/map", params={"role": "Underwater Basket Weaver"}).json()
    assert nothing["us_benchmark"] is None
