"""The dashboard counters must follow the Auto-Apply queue exactly."""

SAMPLE_RESUME = "Experienced Python developer with SQL, Docker, and AWS background."


def _jobs(client, headers, n):
    res = client.post(
        "/api/autoapply/match",
        json={"resume_text": SAMPLE_RESUME, "target_role": "Backend Developer", "max_results": n},
        headers=headers,
    )
    return res.json()["jobs"]


def _summary(client, headers):
    return client.get("/api/dashboard/summary", headers=headers).json()


def test_counters_start_at_zero_for_a_new_account(client, auth_headers):
    body = _summary(client, auth_headers)
    assert body["applications_in_queue"] == 0
    assert body["applications_applied"] == 0


def test_saving_or_drafting_a_job_counts_as_queued(client, auth_headers):
    saved_job, drafted_job = _jobs(client, auth_headers, 2)
    client.post("/api/autoapply/queue", json=saved_job, headers=auth_headers)
    client.post(
        "/api/autoapply/draft",
        json={"job": drafted_job, "resume_text": SAMPLE_RESUME, "tone": "professional"},
        headers=auth_headers,
    )
    body = _summary(client, auth_headers)
    assert body["applications_in_queue"] == 2
    assert body["applications_applied"] == 0


def test_marking_applied_moves_a_job_from_queued_to_sent(client, auth_headers):
    (job,) = _jobs(client, auth_headers, 1)
    item_id = client.post("/api/autoapply/queue", json=job, headers=auth_headers).json()["id"]
    client.patch(f"/api/autoapply/queue/{item_id}", params={"status_value": "applied"}, headers=auth_headers)

    body = _summary(client, auth_headers)
    assert body["applications_in_queue"] == 0
    assert body["applications_applied"] == 1


def test_skipped_jobs_are_not_counted_as_queued(client, auth_headers):
    (job,) = _jobs(client, auth_headers, 1)
    item_id = client.post("/api/autoapply/queue", json=job, headers=auth_headers).json()["id"]
    client.patch(f"/api/autoapply/queue/{item_id}", params={"status_value": "skipped"}, headers=auth_headers)

    body = _summary(client, auth_headers)
    assert body["applications_in_queue"] == 0
    assert body["applications_applied"] == 0
