"""Tests for /api/salary — global salary map."""


def test_salary_map_returns_points_for_default_role(client):
    res = client.get("/api/salary/map")
    assert res.status_code == 200
    body = res.json()
    assert len(body["points"]) > 0
    assert "global_median_usd" in body


def test_salary_map_points_have_expected_fields(client):
    res = client.get("/api/salary/map", params={"role": "Backend Developer"})
    assert res.status_code == 200
    point = res.json()["points"][0]
    for field in ("country", "country_code", "median_salary_usd", "remote_share_pct", "demand_index", "lat", "lon"):
        assert field in point


def test_salary_map_is_deterministic_for_same_role(client):
    first = client.get("/api/salary/map", params={"role": "UX Designer"}).json()
    second = client.get("/api/salary/map", params={"role": "UX Designer"}).json()
    assert first == second


def test_salary_map_reports_market_fields(client):
    body = client.get("/api/salary/map", params={"role": "Data Scientist"}).json()
    for field in ("as_of", "years_ahead", "forecast_year", "avg_growth_pct_yearly", "market_trend"):
        assert field in body
    assert body["years_ahead"] == 0
    point = body["points"][0]
    for field in ("current_salary_usd", "growth_pct_yearly", "change_vs_today_pct", "trend"):
        assert field in point
    assert point["trend"] in ("Rising", "Stable", "Cooling")


def test_future_projection_is_not_lower_than_today(client):
    today = client.get("/api/salary/map", params={"role": "Machine Learning Engineer"}).json()
    future = client.get("/api/salary/map", params={"role": "Machine Learning Engineer", "years_ahead": 5}).json()
    assert future["years_ahead"] == 5
    assert future["forecast_year"] == today["forecast_year"] + 5
    assert future["global_median_usd"] >= today["global_median_usd"]
    # The "today" figure inside a projection must match the plain request.
    assert future["global_current_median_usd"] == today["global_median_usd"]


def test_fast_growing_role_grows_faster_than_routine_role(client):
    hot = client.get("/api/salary/map", params={"role": "AI Engineer"}).json()["avg_growth_pct_yearly"]
    cold = client.get("/api/salary/map", params={"role": "Data Entry Clerk"}).json()["avg_growth_pct_yearly"]
    assert hot > cold


def test_years_ahead_out_of_range_is_rejected(client):
    assert client.get("/api/salary/map", params={"years_ahead": 99}).status_code == 422
    assert client.get("/api/salary/map", params={"years_ahead": -1}).status_code == 422


def test_the_map_covers_the_top_60_countries(client):
    from app.utils.taxonomy import COUNTRIES

    assert len(COUNTRIES) == 60
    codes = [c["code"] for c in COUNTRIES]
    assert len(set(codes)) == 60  # no duplicates
    assert {"HK", "LU", "EE", "HU", "KZ", "BH"} <= set(codes)  # the six added for economy and technology
    for c in COUNTRIES:
        assert -90 <= c["lat"] <= 90 and -180 <= c["lon"] <= 180, c["country"]
        assert 0 < c["cost_index"] <= 1.2, c["country"]
    body = client.get("/api/salary/map", params={"role": "Software Engineer"}).json()
    assert len(body["points"]) == 60
    added = {p["country_code"]: p for p in body["points"] if p["country_code"] in {"HK", "LU", "EE", "HU", "KZ", "BH"}}
    assert len(added) == 6
    assert all(p["confidence"] == "low" for p in added.values())  # no survey data for them: honest estimates


def test_salary_points_report_their_data_source(client):
    body = client.get("/api/salary/map", params={"role": "Data Scientist"}).json()
    assert body["data_source"] in ("model", "live-growth", "live")
    assert all(p["source"] in ("model", "live-growth", "live") for p in body["points"])


def test_salary_trend_global_has_past_today_and_projection(client):
    body = client.get("/api/salary/trend", params={"role": "Data Scientist"}).json()
    kinds = [p["kind"] for p in body["series"]]
    assert body["country"] == "Global median"
    assert kinds.count("past") == 12
    assert kinds.count("today") == 1
    assert kinds.count("projected") == 10
    assert all(p["salary_usd"] > 0 for p in body["series"])


def test_salary_trend_for_one_country(client):
    code = client.get("/api/salary/map", params={"role": "Data Scientist"}).json()["points"][0]["country_code"]
    body = client.get("/api/salary/trend", params={"role": "Data Scientist", "country_code": code}).json()
    assert body["country_code"] == code
    today = next(p for p in body["series"] if p["kind"] == "today")
    assert today["salary_usd"] > 0


def _isolated_live_data(monkeypatch, fx_now):
    """Pin the live inputs so the test never touches the network."""
    from app.services import live_data

    monkeypatch.setattr(live_data, "_enabled", lambda: True)
    monkeypatch.setattr(live_data, "country_wage_growth", lambda code: None)
    monkeypatch.setattr(live_data, "adzuna_market_for_role", lambda role: {})
    monkeypatch.setattr(live_data, "_fx_baseline", lambda: {"EUR": 0.86})
    monkeypatch.setattr(live_data, "_fx", lambda: {"EUR": fx_now})


def test_currency_market_moves_salary_in_dollars(monkeypatch):
    from app.services.market_salary import market_salary_points

    def germany():
        return next(p for p in market_salary_points("Software Engineer") if p["country_code"] == "DE")

    _isolated_live_data(monkeypatch, fx_now=0.86)  # euro unchanged since the survey
    flat = germany()
    assert flat["fx_change_pct"] == 0.0

    _isolated_live_data(monkeypatch, fx_now=0.80)  # euro 7.5% stronger against the dollar
    stronger = germany()
    assert abs(stronger["fx_change_pct"] - 7.5) < 0.2
    assert stronger["current_salary_usd"] > flat["current_salary_usd"]


def test_us_and_dollar_pegged_countries_have_no_currency_effect(monkeypatch):
    from app.services.market_salary import market_salary_points

    _isolated_live_data(monkeypatch, fx_now=0.70)
    by_code = {p["country_code"]: p for p in market_salary_points("Software Engineer")}
    assert by_code["US"]["fx_change_pct"] == 0.0
    assert by_code["AE"]["fx_change_pct"] == 0.0


def test_survey_calibration_is_realistic(monkeypatch):
    """Regression test for the old numbers: Switzerland must not out-earn the US, and
    India must sit near the surveyed ~$19k developer median, not at ~$36k."""
    from app.services import live_data
    from app.services.market_salary import market_salary_points

    monkeypatch.setattr(live_data, "_enabled", lambda: False)  # model only, so the result is stable offline
    by_code = {p["country_code"]: p for p in market_salary_points("Software Engineer")}
    assert by_code["CH"]["current_salary_usd"] < by_code["US"]["current_salary_usd"]
    assert by_code["IN"]["current_salary_usd"] < 0.2 * by_code["US"]["current_salary_usd"]
    assert by_code["IN"]["confidence"] == "medium"
    assert by_code["PK"]["confidence"] == "low"
    assert by_code["PK"]["current_salary_usd"] < by_code["IN"]["current_salary_usd"] * 1.2


def _germany_demand(monkeypatch, unemployment):
    from app.services import live_data
    from app.services.market_salary import market_salary_points

    monkeypatch.setattr(live_data, "_enabled", lambda: True)
    monkeypatch.setattr(live_data, "country_wage_growth", lambda code: None)
    monkeypatch.setattr(live_data, "adzuna_market_for_role", lambda role: {})
    monkeypatch.setattr(live_data, "fx_value_factor", lambda code, on=None: None)
    monkeypatch.setattr(
        live_data, "_world_bank",
        lambda indicator: {"DE": unemployment if indicator == live_data.UNEMPLOYMENT else 2.0},
    )
    return next(p for p in market_salary_points("Software Engineer") if p["country_code"] == "DE")["demand_index"]


def test_tight_labour_market_raises_demand_index(monkeypatch):
    tight = _germany_demand(monkeypatch, unemployment=3.0)
    loose = _germany_demand(monkeypatch, unemployment=12.0)
    assert tight > loose


def test_demand_and_remote_are_bounded_estimates(monkeypatch):
    from app.services import live_data
    from app.services.market_salary import market_salary_points

    monkeypatch.setattr(live_data, "_enabled", lambda: False)
    for role in ("Software Engineer", "Registered Nurse"):
        for p in market_salary_points(role):
            assert 0.05 <= p["demand_index"] <= 1.0
            assert 0 <= p["remote_share_pct"] <= 90
    nurse = {p["country_code"]: p for p in market_salary_points("Registered Nurse")}
    dev = {p["country_code"]: p for p in market_salary_points("Software Engineer")}
    assert nurse["US"]["remote_share_pct"] < dev["US"]["remote_share_pct"]
