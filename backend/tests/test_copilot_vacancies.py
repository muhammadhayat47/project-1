"""Tests for the real vacancies shown under each Career Copilot roadmap. No network: the HTTP
layer is replaced with sample payloads shaped like the real APIs."""
import pytest

from app.services import job_service

JOBICY_SAMPLE = {
    "jobCount": 2,
    "jobs": [
        {
            "id": 777,
            "url": "https://jobicy.com/jobs/777-senior-marketing-specialist",
            "jobTitle": "Senior Marketing Specialist",
            "companyName": "Acme &amp; Co",
            "jobIndustry": ["Marketing"],
            "jobType": ["Full-Time"],
            "jobGeo": "Anywhere",
            "jobExcerpt": "Grow our brand.",
            "jobDescription": "<p>Run <b>SEO</b> and email campaigns.</p>",
            "pubDate": "2026-10-25 09:30:00",
            "salaryMin": 70000,
            "salaryMax": 90000,
            "salaryCurrency": "USD",
            "salaryPeriod": "yearly",
        },
        {
            "id": 778,
            "url": "https://jobicy.com/jobs/778-marketing-analyst",
            "jobTitle": "Marketing Specialist",
            "companyName": "Globex",
            "jobIndustry": ["Marketing"],
            "jobType": ["Contract"],
            "jobGeo": "USA",
            "jobDescription": "<p>Campaign reporting.</p>",
            "pubDate": "2026-10-20 12:00:00",
            "salaryMin": 3000,
            "salaryCurrency": "EUR",
            "salaryPeriod": "monthly",
        },
    ],
}


def _fake_get_json(url, params=None):
    if "jobicy" in url:
        return JOBICY_SAMPLE
    if "remotive" in url:
        return {"jobs": []}
    if "remoteok" in url:
        return [{"legal": "notice"}]
    return {"data": []}


@pytest.fixture()
def feeds_on(monkeypatch):
    monkeypatch.setattr(job_service.live_data, "_enabled", lambda: True)
    monkeypatch.setattr(job_service.settings, "OPEN_JOB_FEEDS_ENABLED", True)
    monkeypatch.setattr(job_service, "_fetch_adzuna", lambda *a, **k: None)
    monkeypatch.setattr(job_service, "_get_json", _fake_get_json)


def test_jobicy_job_is_normalised():
    job = job_service._jobicy_job(JOBICY_SAMPLE["jobs"][0])
    assert job["id"] == "jobicy-777"
    assert job["company"] == "Acme & Co"  # HTML entity decoded
    assert job["remote"] is True and job["source_name"] == "Jobicy"
    assert job["apply_url"] == "https://jobicy.com/jobs/777-senior-marketing-specialist"
    assert job["posted_on"] == "2026-10-25"
    assert job["salary_usd"] == 70000.0
    # a monthly euro salary is never passed off as a yearly dollar figure
    assert job_service._jobicy_job(JOBICY_SAMPLE["jobs"][1])["salary_usd"] is None


def test_vacancies_are_real_and_link_to_the_posting(client, feeds_on):
    body = client.get("/api/copilot/vacancies", params={"role": "Marketing Specialist"}).json()
    assert body["jobs"] and all(j["source"] == "live" for j in body["jobs"])
    assert all(j["apply_url"].startswith("https://jobicy.com/") for j in body["jobs"])
    assert "Jobicy" in body["sources"]
    assert body["notice"] is None
    assert any(l["name"] == "LinkedIn Jobs" for l in body["board_links"])


def test_role_with_no_real_vacancies_gets_no_fake_jobs_but_real_search_links(client, feeds_on):
    body = client.get("/api/copilot/vacancies", params={"role": "Registered Nurse"}).json()
    assert body["jobs"] == []
    assert "No open Registered Nurse vacancies" in body["notice"]
    names = [l["name"] for l in body["board_links"]]
    assert "LinkedIn Jobs" in names and "Google Jobs" in names
    assert all(l["url"].startswith("https://") for l in body["board_links"])


def test_place_filter_and_local_job_boards(client, feeds_on):
    body = client.get("/api/copilot/vacancies", params={"role": "Marketing Specialist", "location": "Pakistan"}).json()
    # "Anywhere" is open to Pakistan; the "USA" listing is not
    assert [j["id"] for j in body["jobs"]] == ["jobicy-777"]
    assert "remote roles open to applicants from Pakistan" in body["notice"]
    assert "Rozee.pk" in [l["name"] for l in body["board_links"]]


def test_vacancies_never_fall_back_to_sample_jobs_when_the_boards_are_down(client):
    # conftest makes every feed fail: the answer must be "nothing found", not demo jobs
    body = client.get("/api/copilot/vacancies", params={"role": "Data Scientist"}).json()
    assert body["jobs"] == []
    assert body["notice"]
    assert body["board_links"]


def test_vacancies_need_a_role(client):
    assert client.get("/api/copilot/vacancies").status_code == 422
