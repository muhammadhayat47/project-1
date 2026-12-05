"""Tests for real data only: postings recorded in the database, hiring trends built from them, and
no sample jobs when nothing real is found. No network: job feeds are replaced with crafted postings."""
from datetime import date, timedelta

import pytest

from app.config import get_settings
from app.services import job_service, posting_log


@pytest.fixture()
def real_mode(monkeypatch):
    """Demo data off (the production default) and Adzuna out of the picture."""
    monkeypatch.setattr(get_settings(), "DEMO_DATA_ENABLED", False)
    monkeypatch.setattr(get_settings(), "OPEN_JOB_FEEDS_ENABLED", True)
    monkeypatch.setattr(job_service.live_data, "_enabled", lambda: True)
    monkeypatch.setattr(job_service, "_fetch_adzuna", lambda *a, **k: None)


def _postings(role_word: str, per_week: dict[int, int]) -> list[dict]:
    """Real-looking postings: per_week maps 'weeks ago' -> how many were posted that week."""
    this_monday = posting_log.today_utc() - timedelta(days=posting_log.today_utc().weekday())
    jobs = []
    for weeks_ago, count in per_week.items():
        posted = this_monday - timedelta(weeks=weeks_ago) + timedelta(days=2)  # a Wednesday
        for k in range(count):
            jobs.append({
                "id": f"test-{role_word}-{weeks_ago}-{k}",
                "source": "live",
                "source_name": "Remotive",
                "title": f"{role_word} Engineer {weeks_ago}-{k}",
                "company": f"Company {weeks_ago}-{k}",
                "location": "Worldwide",
                "remote": True,
                "salary_usd": None,
                "apply_url": f"https://example.com/jobs/{role_word}-{weeks_ago}-{k}",
                "posted_on": posted.isoformat(),
                "description": f"Work on {role_word} systems.",
                "posted_days_ago": 10,
            })
    return jobs


def test_week_label_is_iso():
    assert posting_log.week_label(date(2026, 10, 26)) == "2026-W44"


def test_hiring_trend_is_built_from_recorded_real_postings(client, real_mode, monkeypatch):
    pool = _postings("Blorptastic", {4: 2, 3: 3, 2: 4, 1: 5})
    monkeypatch.setattr(job_service, "_open_pool", lambda: pool)

    body = client.get("/api/hiring/forecast", params={"role": "Blorptastic Engineer"}).json()

    assert body["has_real_data"] is True
    assert body["history_is_simulated"] is False
    assert body["period_unit"] == "week"
    assert body["data_source"] == "recorded-postings"
    assert [p["value"] for p in body["history"]] == [2.0, 3.0, 4.0, 5.0]  # real counts per week, oldest first
    assert body["history"][0]["period"] < body["history"][-1]["period"]
    assert body["forecast"] and len(body["forecast"]) <= len(body["history"])
    assert body["hiring_momentum"] == "Accelerating"
    assert "Real data" in body["data_note"]
    # the companies list comes from the same real postings, each linking to its posting
    assert body["top_companies_source"] == "live"
    assert all(c["is_real"] and c["apply_url"].startswith("https://example.com/") for c in body["top_hiring_companies"])


def test_recording_is_idempotent(client, real_mode, monkeypatch):
    pool = _postings("Quuxify", {4: 2, 3: 3, 2: 4, 1: 5})
    monkeypatch.setattr(job_service, "_open_pool", lambda: pool)
    first = client.get("/api/hiring/forecast", params={"role": "Quuxify Engineer"}).json()
    second = client.get("/api/hiring/forecast", params={"role": "Quuxify Engineer"}).json()
    assert first["records_stored"] >= 14
    assert second["records_stored"] == first["records_stored"]  # the same postings are never stored twice
    assert second["history"] == first["history"]


def test_not_enough_real_data_means_no_chart_and_no_made_up_numbers(client, real_mode, monkeypatch):
    monkeypatch.setattr(job_service, "_open_pool", lambda: [])
    body = client.get("/api/hiring/forecast", params={"role": "Zzyzx Specialist"}).json()
    assert body["has_real_data"] is False
    assert body["history"] == [] and body["forecast"] == []
    assert body["history_is_simulated"] is False
    assert body["hiring_momentum"] == "Not enough data"
    assert "Not enough real data yet" in body["data_note"]
    assert body["top_hiring_companies"] == [] and body["top_companies_source"] == "none"


def test_dashboard_market_pulse_survives_having_no_real_data(client, real_mode, monkeypatch):
    monkeypatch.setattr(job_service, "_open_pool", lambda: [])
    body = client.get("/api/dashboard/market-pulse", params={"role": "Zzyzx Specialist"}).json()
    assert body["hiring"]["month_to_date"] is None
    assert body["hiring"]["has_real_data"] is False
    assert body["hiring"]["momentum"] == "Not enough data"


def test_a_little_real_data_is_drawn_without_a_forecast(client, real_mode, monkeypatch):
    # 4 real postings over 3 weeks: too few for a forecast (needs 10) but enough to draw the real counts
    monkeypatch.setattr(job_service, "_open_pool", lambda: _postings("Flimflam", {3: 1, 2: 1, 1: 2}))
    body = client.get("/api/hiring/forecast", params={"role": "Flimflam Engineer"}).json()
    assert body["early_data"] is True and body["has_real_data"] is True
    assert body["history_is_simulated"] is False
    assert sum(p["value"] for p in body["history"]) == 4  # exactly the real postings, nothing invented
    assert body["forecast"] == []  # no forecast from so little history
    assert body["hiring_momentum"] == "Not enough data"
    assert "Early data" in body["data_note"]


def test_a_role_without_data_suggests_roles_that_have_some(client, real_mode, monkeypatch):
    monkeypatch.setattr(job_service, "_open_pool", lambda: _postings("Software", {1: 5}))
    body = client.get("/api/hiring/forecast", params={"role": "Zzyzx Specialist"}).json()
    assert body["history"] == []
    suggested = {s["role"]: s["postings"] for s in body["suggested_roles"]}
    assert suggested.get("Software Engineer", 0) >= 3


def test_demo_mode_still_works_when_switched_on(client):
    # conftest turns DEMO_DATA_ENABLED on, like an offline demo
    body = client.get("/api/hiring/forecast", params={"role": "Data Scientist"}).json()
    assert body["history_is_simulated"] is True and body["period_unit"] == "month"
    assert len(body["history"]) == 24


def test_auto_apply_shows_no_sample_jobs_when_nothing_real_is_found(client, real_mode):
    body = client.post(
        "/api/autoapply/match",
        json={"resume_text": "Welder.", "target_role": "Underwater Basket Weaver", "max_results": 5},
    ).json()
    assert body["jobs"] == [] and body["total_considered"] == 0
    assert body["data_source"] == "none"
    assert "No live Underwater Basket Weaver vacancies" in body["notice"]
    names = [l["name"] for l in body["board_links"]]
    assert "LinkedIn Jobs" in names and "Google Jobs" in names


def test_auto_apply_with_a_place_points_to_local_boards_instead_of_sample_jobs(client, real_mode):
    body = client.post(
        "/api/autoapply/match",
        json={"resume_text": "Nurse.", "target_role": "Registered Nurse", "target_location": "Pakistan", "max_results": 5},
    ).json()
    assert body["jobs"] == [] and body["data_source"] == "none"
    assert "No real Registered Nurse vacancies could be shown for Pakistan" in body["notice"]
    assert "Rozee.pk" in [l["name"] for l in body["board_links"]]


def test_copilot_vacancies_are_recorded_for_hiring_trends(client, real_mode, monkeypatch):
    ask = {"role": "Zzyzx Specialist"}
    monkeypatch.setattr(job_service, "_open_pool", lambda: [])
    before = client.get("/api/hiring/forecast", params=ask).json()["records_stored"]

    monkeypatch.setattr(job_service, "_open_pool", lambda: _postings("Wibblex", {1: 3}))
    vacancies = client.get("/api/copilot/vacancies", params={"role": "Wibblex Engineer"}).json()
    assert len(vacancies["jobs"]) == 3

    monkeypatch.setattr(job_service, "_open_pool", lambda: [])  # so only the vacancies call could have stored them
    after = client.get("/api/hiring/forecast", params=ask).json()["records_stored"]
    assert after == before + 3
