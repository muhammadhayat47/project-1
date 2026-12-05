"""Tests for /api/risk — AI job automation risk assessment."""


def test_assess_returns_valid_risk_level(client):
    res = client.post("/api/risk/assess", json={"job_title": "Data Entry Clerk"})
    assert res.status_code == 200
    body = res.json()
    assert body["risk_level"] in ("Low", "Medium", "High")
    assert 0 <= body["risk_score_pct"] <= 100
    assert len(body["drivers"]) > 0
    assert len(body["resilience_tips"]) > 0


def test_assess_probability_breakdown_sums_close_to_100(client):
    res = client.post("/api/risk/assess", json={"job_title": "Truck Driver"})
    body = res.json()
    total = sum(body["probability_breakdown"].values())
    assert 99 <= total <= 101  # allow for rounding


def test_assess_requires_job_title(client):
    res = client.post("/api/risk/assess", json={})
    assert res.status_code == 422


def test_assess_accepts_optional_description(client):
    res = client.post(
        "/api/risk/assess",
        json={"job_title": "Software Engineer", "job_description": "Designs and builds novel systems requiring judgment."},
    )
    assert res.status_code == 200


def test_known_job_is_scored_from_its_stored_scores(client):
    body = client.post("/api/risk/assess", json={"job_title": "  data   ENTRY clerk "}).json()
    assert body["basis"] == "known_job" and body["confidence"] == "high"
    assert body["similar_jobs"] == []
    assert body["risk_level"] == "High"


def test_all_app_job_titles_are_known_jobs(client):
    from app.utils.taxonomy import JOB_TITLES

    for title in JOB_TITLES:
        body = client.post("/api/risk/assess", json={"job_title": title}).json()
        assert body["basis"] == "known_job", title


def test_unseen_job_is_estimated_from_similar_known_jobs(client):
    body = client.post("/api/risk/assess", json={"job_title": "Senior Data Entry Operator"}).json()
    assert body["basis"] == "estimated"
    assert "Data Entry Clerk" in body["similar_jobs"]
    assert body["risk_level"] == "High"
    assert body["confidence"] in ("medium", "low")
    assert body["note"]


def test_a_title_that_matches_nothing_gets_no_made_up_answer(client):
    body = client.post("/api/risk/assess", json={"job_title": "Zzzz Qqqq"}).json()
    assert body["basis"] == "estimated" and body["confidence"] == "very_low"
    assert body["similar_jobs"] == []
    assert "could not match" in body["note"]
    # the numbers are just the data's overall class shares, not a confident verdict
    assert max(body["probability_breakdown"].values()) < 60


def test_description_changes_the_estimate_for_an_unseen_job(client):
    description = "Types verbatim transcripts of court hearings, repetitive typing and proofreading of records"
    with_desc = client.post("/api/risk/assess", json={"job_title": "Court Reporter", "job_description": description}).json()
    assert with_desc["basis"] == "estimated"
    assert with_desc["risk_level"] == "High"
