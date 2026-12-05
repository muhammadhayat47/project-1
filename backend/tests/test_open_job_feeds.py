"""Tests for the real, keyless job feeds (Remotive + RemoteOK + Arbeitnow). No network: the
HTTP layer is replaced with sample payloads shaped like the real APIs."""
from app.services import job_service

REMOTIVE_SAMPLE = {
    "jobs": [
        {
            "id": 101,
            "url": "https://remotive.com/remote-jobs/software-dev/senior-python-developer-101",
            "title": "Senior Python Developer",
            "company_name": "Acme",
            "category": "Software Development",
            "tags": ["python", "django"],
            "job_type": "full_time",
            "publication_date": "2026-10-20T10:00:00",
            "candidate_required_location": "Worldwide",
            "salary": "$31,2k- $52k",
            "description": "<p>Build APIs with <b>Python</b> &amp; SQL.</p>",
        },
        {
            "id": 102,
            "url": "https://remotive.com/remote-jobs/marketing/social-media-manager-102",
            "title": "Social Media Manager",
            "company_name": "Brandly",
            "category": "Marketing",
            "tags": ["social"],
            "publication_date": "2026-10-21T09:00:00",
            "candidate_required_location": "USA Only",
            "description": "<p>Run our channels.</p>",
        },
    ]
}

ARBEITNOW_SAMPLE = {
    "data": [
        {
            "slug": "python-backend-engineer-berlin-555",
            "company_name": "Berlin Tech GmbH",
            "title": "Python Backend Engineer",
            "description": "<p>Work on Python services.</p>",
            "remote": False,
            "url": "https://www.arbeitnow.com/view/python-backend-engineer-berlin-555",
            "tags": ["Software Development"],
            "job_types": ["full time"],
            "location": "Berlin",
            "created_at": 1790000000,  # unix timestamp, as the real API sends it
        }
    ]
}


# RemoteOK answers with a list whose first element is a legal notice, not a job.
REMOTEOK_SAMPLE = [
    {"last_updated": 1790000000, "legal": "Please link back to Remote OK and credit it as the source."},
    {
        "id": "900001",
        "slug": "data-analyst-globex-900001",
        "epoch": "1790000000",
        "date": "2026-10-22T08:00:00+00:00",
        "company": "Globex",
        "position": "Data Analyst",
        "tags": ["sql", "analytics", "python"],
        "location": "Worldwide",
        "salary_min": 60000,
        "salary_max": 90000,
        "description": "<p>Analyse product data with <b>SQL</b>.</p>",
        "apply_url": "https://remoteok.com/l/900001",
        "url": "https://remoteok.com/remote-jobs/remote-data-analyst-globex-900001",
    },
    {
        "id": "900002",
        "company": "Initech",
        "position": "Data Analyst",
        "tags": ["sql"],
        "location": "USA",
        "salary_min": 0,
        "description": "<p>US-based analyst.</p>",
        "url": "/remote-jobs/remote-data-analyst-initech-900002",
        "epoch": "1789900000",
    },
]


def _fake_get_json(url, params=None):
    if "remotive" in url:
        return REMOTIVE_SAMPLE
    if "remoteok" in url:
        return REMOTEOK_SAMPLE
    return ARBEITNOW_SAMPLE


import pytest


@pytest.fixture()
def open_feeds_on(monkeypatch):
    """Feeds enabled and serving the sample payloads, whatever backend/.env says."""
    monkeypatch.setattr(job_service.live_data, "_enabled", lambda: True)
    monkeypatch.setattr(job_service.settings, "OPEN_JOB_FEEDS_ENABLED", True)
    monkeypatch.setattr(job_service, "_fetch_adzuna", lambda *a, **k: None)
    monkeypatch.setattr(job_service, "_get_json", _fake_get_json)


def test_clean_html_strips_tags_and_entities():
    assert job_service._clean_html("<p>Build APIs with <b>Python</b> &amp; SQL.</p>") == "Build APIs with Python & SQL."
    assert job_service._clean_html(None) == ""


def test_remotive_job_is_normalised():
    job = job_service._remotive_job(REMOTIVE_SAMPLE["jobs"][0])
    assert job["id"] == "remotive-101"
    assert job["remote"] is True
    assert job["source"] == "live" and job["source_name"] == "Remotive"
    assert job["apply_url"].startswith("https://remotive.com/")
    assert job["posted_on"] == "2026-10-20"
    assert job["salary_usd"] is None  # free-text salary is never guessed into a number


def test_arbeitnow_job_handles_unix_timestamp():
    job = job_service._arbeitnow_job(ARBEITNOW_SAMPLE["data"][0])
    assert job["source_name"] == "Arbeitnow"
    assert job["remote"] is False
    assert job["posted_on"]  # converted from the unix timestamp


def test_role_filter_keeps_only_relevant_listings():
    pool = [job_service._remotive_job(i) for i in REMOTIVE_SAMPLE["jobs"]]
    kept = job_service._filter_by_role(pool, "Python Developer")
    assert [j["title"] for j in kept] == ["Senior Python Developer"]
    assert all("_tags" not in j for j in kept)


def test_location_filter_keeps_worldwide_and_matching_places():
    pool = [job_service._remotive_job(i) for i in REMOTIVE_SAMPLE["jobs"]]
    pool += [job_service._arbeitnow_job(i) for i in ARBEITNOW_SAMPLE["data"]]
    kept = job_service._filter_by_location(pool, "Germany")
    # "Worldwide" stays; "USA Only" and "Berlin" do not name Germany
    assert {j["id"] for j in kept} == {"remotive-101"}
    assert len(job_service._filter_by_location(pool, None)) == 3


def test_match_uses_real_feeds_when_available(client, open_feeds_on):
    body = client.post(
        "/api/autoapply/match",
        json={"resume_text": "Python developer with SQL experience.", "target_role": "Python Developer", "max_results": 5},
    ).json()
    assert body["data_source"] == "live"
    assert set(body["sources"]) <= {"Remotive", "RemoteOK", "Arbeitnow"}
    assert body["jobs"] and all(j["source"] == "live" for j in body["jobs"])
    assert all(j["source_name"] for j in body["jobs"])


def test_match_falls_back_to_demo_when_nothing_relevant(client, open_feeds_on):
    body = client.post(
        "/api/autoapply/match",
        json={"resume_text": "Welder.", "target_role": "Underwater Basket Weaver", "max_results": 3},
    ).json()
    assert body["data_source"] == "demo"
    assert body["sources"] == []


# ---- a place was asked for: never show jobs from somewhere else --------------------------
def test_demo_listings_follow_the_requested_place():
    from app.services.seed_data import job_seed_listings

    jobs = job_seed_listings("Data Analyst", "Pakistan", False, limit=30)
    assert {j["location"] for j in jobs} <= {"Pakistan", "Remote"}  # no random Thailand / Australia
    anywhere = job_seed_listings("Data Analyst", None, False, limit=30)
    assert len({j["location"] for j in anywhere}) > 2  # with no place asked for, locations still vary


def test_place_with_no_real_jobs_returns_nothing_not_fake_jobs(client, open_feeds_on):
    body = client.post(
        "/api/autoapply/match",
        json={"resume_text": "Social media.", "target_role": "Social Media Manager", "target_location": "Pakistan", "max_results": 5},
    ).json()
    assert body["jobs"] == []  # the only feed match is "USA Only", which excludes Pakistan
    assert body["data_source"] == "live"
    assert "Pakistan" in body["notice"]
    names = [l["name"] for l in body["board_links"]]
    assert "Rozee.pk" in names and "LinkedIn Jobs" in names
    assert all(l["url"].startswith("https://") for l in body["board_links"])


def test_worldwide_remote_jobs_are_offered_with_an_honest_note(client, open_feeds_on):
    body = client.post(
        "/api/autoapply/match",
        json={"resume_text": "Python SQL.", "target_role": "Python Developer", "target_location": "Pakistan", "max_results": 5},
    ).json()
    assert [j["id"] for j in body["jobs"]] == ["remotive-101"]  # "Worldwide" is open to Pakistan
    assert "remote roles" in body["notice"]


def test_adzuna_is_not_used_for_a_country_it_does_not_cover(monkeypatch):
    monkeypatch.setattr(job_service.live_data, "_enabled", lambda: True)
    monkeypatch.setattr(job_service.settings, "ADZUNA_APP_ID", "id")
    monkeypatch.setattr(job_service.settings, "ADZUNA_APP_KEY", "key")

    def _boom(*a, **k):
        raise AssertionError("Adzuna must not be asked about Pakistan")

    monkeypatch.setattr(job_service, "_adzuna_listings", _boom)
    assert job_service._fetch_adzuna("Data Analyst", "Pakistan", False, 10) is None


def test_no_place_means_no_notice_or_links(client, open_feeds_on):
    body = client.post(
        "/api/autoapply/match",
        json={"resume_text": "Python SQL.", "target_role": "Python Developer", "max_results": 5},
    ).json()
    assert body["notice"] is None and body["board_links"] == []


def test_a_city_finds_its_countrys_job_boards_and_listings():
    links = {l["name"]: l["url"] for l in job_service._board_links("Data Analyst", "London")}
    assert links["Indeed"].startswith("https://uk.indeed.com/jobs?q=Data%20Analyst")
    assert "l=London" in links["Indeed"]
    assert "location=London" in links["LinkedIn Jobs"]

    uk_only = {"id": "x", "title": "Data Analyst", "location": "UK Only", "remote": True, "company": "Acme", "description": ""}
    usa_only = {**uk_only, "id": "y", "location": "USA Only"}
    kept = job_service._filter_by_location([uk_only, usa_only], "London")
    assert [j["id"] for j in kept] == ["x"]  # a UK-wide remote job is open to someone in London


def test_live_jobs_link_to_the_real_posting(client, open_feeds_on):
    body = client.post(
        "/api/autoapply/match",
        json={"resume_text": "Python SQL.", "target_role": "Python Developer", "max_results": 5},
    ).json()
    job = body["jobs"][0]
    assert job["source"] == "live"
    assert job["apply_url"].startswith("https://remotive.com/")  # the posting page, where "Apply" leads to the company


# ---- RemoteOK ------------------------------------------------------------------------
def test_remoteok_job_is_normalised():
    job = job_service._remoteok_job(REMOTEOK_SAMPLE[1])
    assert job["id"] == "remoteok-900001"
    assert job["title"] == "Data Analyst" and job["company"] == "Globex"
    assert job["salary_usd"] == 60000.0
    assert job["remote"] is True
    assert job["source_name"] == "RemoteOK"
    assert job["apply_url"] == "https://remoteok.com/remote-jobs/remote-data-analyst-globex-900001"  # RemoteOK's terms: link back
    assert job["posted_on"] == "2026-10-22"
    # relative links are made absolute; a salary of 0 means "not disclosed", never a real number
    other = job_service._remoteok_job(REMOTEOK_SAMPLE[2])
    assert other["apply_url"].startswith("https://remoteok.com/remote-jobs/")
    assert other["salary_usd"] is None
    assert other["posted_on"]  # from the unix epoch


def test_remoteok_legal_notice_is_not_a_job(monkeypatch):
    monkeypatch.setattr(job_service, "_get_json", _fake_get_json)
    jobs = job_service._fetch_remoteok()
    assert [j["id"] for j in jobs] == ["remoteok-900001", "remoteok-900002"]


def test_data_analyst_search_returns_remoteok_vacancies_with_a_link(client, open_feeds_on):
    body = client.post(
        "/api/autoapply/match",
        json={"resume_text": "SQL and Python analytics.", "target_role": "Data Analyst", "max_results": 5},
    ).json()
    assert body["data_source"] == "live"
    assert "RemoteOK" in body["sources"]
    assert all(j["apply_url"].startswith("https://remoteok.com/") for j in body["jobs"])


def test_the_same_vacancy_on_two_boards_is_listed_once():
    a = {"title": "Data Analyst", "company": "Globex", "id": "remotive-1"}
    b = {"title": "data analyst ", "company": "GLOBEX", "id": "remoteok-1"}
    c = {"title": "Data Analyst", "company": "Initech", "id": "remoteok-2"}
    assert [j["id"] for j in job_service._dedupe([a, b, c])] == ["remotive-1", "remoteok-2"]


def test_bad_remoteok_response_is_rejected(monkeypatch):
    monkeypatch.setattr(job_service, "_get_json", lambda url, params=None: {"error": "rate limited"})
    import pytest as _pytest

    with _pytest.raises(ValueError):
        job_service._fetch_remoteok()


# ---- Hiring Trends: top companies are real and clickable ------------------------------
def test_live_top_companies_come_from_real_vacancies(open_feeds_on):
    rows = job_service.live_top_companies("Data Analyst")
    assert {r["company"] for r in rows} == {"Globex", "Initech"}
    globex = next(r for r in rows if r["company"] == "Globex")
    assert globex["open_roles"] == 1
    assert globex["apply_url"].startswith("https://remoteok.com/")
    assert globex["source_name"] == "RemoteOK"
    # a place narrows the list: "USA" listings are not open to Pakistan
    in_pk = job_service.live_top_companies("Data Analyst", "Pakistan")
    assert [r["company"] for r in in_pk] == ["Globex"]


def test_live_top_companies_is_none_when_nothing_matches(open_feeds_on):
    assert job_service.live_top_companies("Underwater Basket Weaver") is None


def test_hiring_page_shows_real_clickable_companies_when_feeds_work(client, open_feeds_on):
    body = client.get("/api/hiring/forecast", params={"role": "Data Analyst"}).json()
    assert body["top_companies_source"] == "live"
    assert all(c["is_real"] and c["apply_url"].startswith("https://") for c in body["top_hiring_companies"])
    assert "real" in body["data_note"]


def test_hiring_page_marks_sample_companies_when_there_are_no_live_vacancies(client):
    body = client.get("/api/hiring/forecast", params={"role": "Data Analyst"}).json()
    assert body["top_companies_source"] == "sample"
    assert all(c["is_real"] is False for c in body["top_hiring_companies"])
    assert not any("apply_url" in c for c in body["top_hiring_companies"])
