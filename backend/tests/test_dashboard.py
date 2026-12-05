"""Tests for /api/dashboard and /api/health."""


def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert "ai_enabled" in body
    assert "live_jobs_enabled" in body
    assert "email_enabled" in body


def test_dashboard_summary_unauthenticated(client):
    res = client.get("/api/dashboard/summary")
    assert res.status_code == 200
    body = res.json()
    assert body["signed_in"] is False
    assert body["resumes_uploaded"] == 0


def test_dashboard_summary_authenticated_reflects_activity(client, auth_headers):
    # Generate one roadmap so the dashboard has something to count.
    client.post(
        "/api/copilot/roadmap",
        json={"target_role": "QA Engineer", "known_skills": []},
        headers=auth_headers,
    )
    res = client.get("/api/dashboard/summary", headers=auth_headers)
    assert res.status_code == 200
    body = res.json()
    assert body["signed_in"] is True
    assert body["roadmaps_generated"] >= 1


def test_market_pulse_returns_live_snapshot(client):
    res = client.get("/api/dashboard/market-pulse")
    assert res.status_code == 200
    body = res.json()
    assert body["focus_role"]
    assert body["salary"]["global_median_usd"] > 0
    assert body["salary"]["data_source"] in ("model", "live-growth", "live")
    assert body["hiring"]["momentum"] in ("Accelerating", "Stable", "Cooling")
    assert body["hiring"]["month_to_date"]["expected_full_month"] >= 0
    growth = [m["growth_pct_yearly"] for m in body["movers"]]
    assert len(growth) >= 2
    assert growth == sorted(growth, reverse=True)


def test_market_pulse_accepts_a_role(client):
    body = client.get("/api/dashboard/market-pulse", params={"role": "Data Scientist"}).json()
    assert body["focus_role"] == "Data Scientist"
