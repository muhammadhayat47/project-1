"""Tests for /api/hiring — forecast + role list."""


def test_list_roles_returns_nonempty_list(client):
    res = client.get("/api/hiring/roles")
    assert res.status_code == 200
    assert isinstance(res.json()["roles"], list)
    assert len(res.json()["roles"]) > 0


def test_list_roles_has_50_plus_fields_including_core_it_data_roles(client):
    roles = client.get("/api/hiring/roles").json()["roles"]
    assert len(roles) >= 50
    assert len(roles) == len(set(roles))  # no duplicates
    for expected in ("Data Scientist", "Data Analyst", "Business Analyst", "Software Engineer",
                     "Cybersecurity Analyst", "IT Support Specialist"):
        assert expected in roles


def test_every_listed_role_has_an_anchored_salary(client):
    """Each role in the dropdown should have a real base salary, not fall
    through to the hash-based fallback used for unknown free-text roles."""
    from app.services.seed_data import ROLE_BASE_SALARY_USD

    roles = client.get("/api/hiring/roles").json()["roles"]
    missing = [r for r in roles if r.lower() not in ROLE_BASE_SALARY_USD]
    assert missing == []


def test_forecast_default_params(client):
    res = client.get("/api/hiring/forecast")
    assert res.status_code == 200
    body = res.json()
    assert "history" in body
    assert "forecast" in body
    assert len(body["history"]) > 0
    assert len(body["forecast"]) > 0


def test_forecast_respects_horizon(client):
    res = client.get("/api/hiring/forecast", params={"role": "Data Scientist", "horizon": 3})
    assert res.status_code == 200
    assert len(res.json()["forecast"]) == 3


def test_forecast_rejects_out_of_range_horizon(client):
    res = client.get("/api/hiring/forecast", params={"horizon": 99})
    assert res.status_code == 422


def test_forecast_is_deterministic_for_same_inputs(client):
    """Same role/location/horizon should always produce the same numbers —
    this keeps demos and screenshots reproducible across restarts."""
    params = {"role": "Product Manager", "location": "United States", "horizon": 4}
    first = client.get("/api/hiring/forecast", params=params).json()
    second = client.get("/api/hiring/forecast", params=params).json()
    assert first["forecast"] == second["forecast"]


def test_history_rolls_forward_with_the_calendar():
    """A month later, the window slides by one month: every month that is still
    in view keeps its value, so the chart moves with real time."""
    from datetime import date

    from app.services.seed_data import hiring_history_for_role

    march = hiring_history_for_role("Data Scientist", "Global", as_of=date(2026, 3, 10))
    april = hiring_history_for_role("Data Scientist", "Global", as_of=date(2026, 4, 10))
    assert len(march) == len(april) == 24
    assert march[1:] == april[:-1]


def test_forecast_includes_live_market_fields(client):
    body = client.get("/api/hiring/forecast", params={"role": "Data Scientist"}).json()
    assert body["data_source"] in ("model", "live-macro", "live-jobs")
    assert body["as_of"]
    mtd = body["month_to_date"]
    assert 0 < mtd["month_progress_pct"] <= 100
    assert mtd["expected_full_month"] >= 0


def test_macro_market_signal_follows_the_world_data(monkeypatch):
    """The live signal must react to real unemployment/growth figures, not sit at +0%."""
    from types import SimpleNamespace

    from app.services import live_data

    monkeypatch.setattr(live_data, "_enabled", lambda: True)
    monkeypatch.setattr(live_data, "settings", SimpleNamespace(live_jobs_enabled=False))

    # Low unemployment + healthy growth -> hiring running hotter than normal
    monkeypatch.setattr(live_data, "_world_bank", lambda ind: {"1W": 4.9 if ind == live_data.UNEMPLOYMENT else 2.1})
    hot = live_data.hiring_market_tilt("Data Scientist", "Global")
    assert hot["source"] == "live-macro"
    assert hot["tilt"] > 0.005
    assert "unemployment 4.9%" in hot["detail"]

    # High unemployment + weak growth -> cooler than normal
    monkeypatch.setattr(live_data, "_world_bank", lambda ind: {"1W": 9.0 if ind == live_data.UNEMPLOYMENT else 0.5})
    assert live_data.hiring_market_tilt("Data Scientist", "Global")["tilt"] < 0
