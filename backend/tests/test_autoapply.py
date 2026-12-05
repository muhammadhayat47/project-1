"""Tests for /api/autoapply — job matching, cover-letter drafting, and the queue."""

SAMPLE_RESUME = "Experienced Python developer with SQL, Docker, and AWS background."


def test_match_returns_ranked_jobs(client):
    res = client.post(
        "/api/autoapply/match",
        json={"resume_text": SAMPLE_RESUME, "target_role": "Backend Developer", "max_results": 5},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["query_role"] == "Backend Developer"
    assert len(body["jobs"]) <= 5
    # Results should be sorted by match score, descending.
    scores = [j["match_score_pct"] for j in body["jobs"] if j["match_score_pct"] is not None]
    assert scores == sorted(scores, reverse=True)


def test_match_remote_only_filters_results(client):
    res = client.post(
        "/api/autoapply/match",
        json={"resume_text": SAMPLE_RESUME, "target_role": "Backend Developer", "remote_only": True, "max_results": 20},
    )
    body = res.json()
    assert all(job["remote"] for job in body["jobs"])


def test_draft_generates_cover_letter(client):
    match_res = client.post(
        "/api/autoapply/match",
        json={"resume_text": SAMPLE_RESUME, "target_role": "Backend Developer", "max_results": 1},
    )
    job = match_res.json()["jobs"][0]

    draft_res = client.post(
        "/api/autoapply/draft",
        json={"job": job, "resume_text": SAMPLE_RESUME, "tone": "professional"},
    )
    assert draft_res.status_code == 200
    body = draft_res.json()
    assert body["cover_letter"]
    assert body["source"] in ("openai", "template")
    assert isinstance(body["resume_bullet_suggestions"], list)


def test_queue_requires_authentication(client):
    res = client.get("/api/autoapply/queue")
    assert res.status_code in (401, 403)


def test_draft_then_queue_then_update_status(client, auth_headers):
    match_res = client.post(
        "/api/autoapply/match",
        json={"resume_text": SAMPLE_RESUME, "target_role": "Backend Developer", "max_results": 1},
        headers=auth_headers,
    )
    job = match_res.json()["jobs"][0]

    client.post(
        "/api/autoapply/draft",
        json={"job": job, "resume_text": SAMPLE_RESUME, "tone": "concise"},
        headers=auth_headers,
    )

    queue_res = client.get("/api/autoapply/queue", headers=auth_headers)
    assert queue_res.status_code == 200
    queue = queue_res.json()["queue"]
    assert len(queue) >= 1

    item_id = queue[0]["id"]
    update_res = client.patch(
        f"/api/autoapply/queue/{item_id}",
        params={"status_value": "applied"},
        headers=auth_headers,
    )
    assert update_res.status_code == 200
    assert update_res.json()["status"] == "applied"


def test_update_queue_item_rejects_invalid_status(client, auth_headers):
    res = client.patch(
        "/api/autoapply/queue/1",
        params={"status_value": "not-a-real-status"},
        headers=auth_headers,
    )
    assert res.status_code == 400


def test_update_nonexistent_queue_item_returns_404(client, auth_headers):
    res = client.patch(
        "/api/autoapply/queue/999999",
        params={"status_value": "applied"},
        headers=auth_headers,
    )
    assert res.status_code == 404


def _first_job(client, headers=None):
    res = client.post(
        "/api/autoapply/match",
        json={"resume_text": SAMPLE_RESUME, "target_role": "Backend Developer", "max_results": 1},
        headers=headers,
    )
    return res.json()["jobs"][0]


def test_redrafting_the_same_job_does_not_create_duplicate_queue_entries(client, auth_headers):
    """Switching tone in the draft window re-drafts the same job; the queue
    must keep a single entry for it."""
    job = _first_job(client, auth_headers)
    for tone in ("professional", "enthusiastic", "concise"):
        res = client.post(
            "/api/autoapply/draft",
            json={"job": job, "resume_text": SAMPLE_RESUME, "tone": tone},
            headers=auth_headers,
        )
        assert res.status_code == 200

    queue = client.get("/api/autoapply/queue", headers=auth_headers).json()["queue"]
    assert len(queue) == 1
    assert queue[0]["status"] == "drafted"


def test_save_to_queue_adds_a_queued_entry(client, auth_headers):
    job = _first_job(client, auth_headers)
    res = client.post("/api/autoapply/queue", json=job, headers=auth_headers)
    assert res.status_code == 201
    assert res.json()["status"] == "queued"
    assert res.json()["already_saved"] is False

    queue = client.get("/api/autoapply/queue", headers=auth_headers).json()["queue"]
    assert len(queue) == 1
    assert queue[0]["job_title"] == job["title"]


def test_saving_the_same_job_twice_is_idempotent(client, auth_headers):
    job = _first_job(client, auth_headers)
    client.post("/api/autoapply/queue", json=job, headers=auth_headers)
    second = client.post("/api/autoapply/queue", json=job, headers=auth_headers)
    assert second.json()["already_saved"] is True

    queue = client.get("/api/autoapply/queue", headers=auth_headers).json()["queue"]
    assert len(queue) == 1


def test_drafting_a_saved_job_upgrades_it_to_drafted(client, auth_headers):
    job = _first_job(client, auth_headers)
    client.post("/api/autoapply/queue", json=job, headers=auth_headers)
    client.post(
        "/api/autoapply/draft",
        json={"job": job, "resume_text": SAMPLE_RESUME, "tone": "professional"},
        headers=auth_headers,
    )
    queue = client.get("/api/autoapply/queue", headers=auth_headers).json()["queue"]
    assert len(queue) == 1
    assert queue[0]["status"] == "drafted"


def test_redrafting_an_applied_job_keeps_it_applied(client, auth_headers):
    job = _first_job(client, auth_headers)
    client.post(
        "/api/autoapply/draft",
        json={"job": job, "resume_text": SAMPLE_RESUME, "tone": "professional"},
        headers=auth_headers,
    )
    item_id = client.get("/api/autoapply/queue", headers=auth_headers).json()["queue"][0]["id"]
    client.patch(f"/api/autoapply/queue/{item_id}", params={"status_value": "applied"}, headers=auth_headers)

    client.post(
        "/api/autoapply/draft",
        json={"job": job, "resume_text": SAMPLE_RESUME, "tone": "concise"},
        headers=auth_headers,
    )
    queue = client.get("/api/autoapply/queue", headers=auth_headers).json()["queue"]
    assert len(queue) == 1
    assert queue[0]["status"] == "applied"  # a re-draft must never undo "applied"


def test_save_to_queue_requires_authentication(client):
    job = _first_job(client)
    res = client.post("/api/autoapply/queue", json=job)
    assert res.status_code in (401, 403)


def test_match_reports_data_source(client):
    body = client.post(
        "/api/autoapply/match",
        json={"resume_text": SAMPLE_RESUME, "target_role": "Backend Developer", "max_results": 3},
    ).json()
    assert body["data_source"] in ("live", "demo")
    assert body["fetched_at"]
    assert all(j["source"] in ("live", "demo") for j in body["jobs"])


def test_demo_feed_moves_with_the_calendar():
    """Listings age one day per day, and expired ones are replaced by new postings."""
    from datetime import date

    from app.services.seed_data import job_seed_listings

    day1 = job_seed_listings("Backend Developer", None, False, limit=24, as_of=date(2026, 6, 10))
    day2 = job_seed_listings("Backend Developer", None, False, limit=24, as_of=date(2026, 6, 11))
    age_by_id = {j["id"]: j["posted_days_ago"] for j in day1}
    still_listed = [j for j in day2 if j["id"] in age_by_id]
    assert still_listed  # most listings carry over from one day to the next
    assert all(j["posted_days_ago"] == age_by_id[j["id"]] + 1 for j in still_listed)
    # ...and the feed is not frozen: over a few weeks brand-new postings appear.
    later = job_seed_listings("Backend Developer", None, False, limit=24, as_of=date(2026, 7, 10))
    assert {j["id"] for j in later} != {j["id"] for j in day1}
