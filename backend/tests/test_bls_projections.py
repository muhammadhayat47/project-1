"""Tests for the official US job outlook (BLS Employment Projections 2025-35) and where it appears."""
from app.services import bls_projections, us_wages


def test_known_jobs_have_the_official_outlook():
    ds = bls_projections.official_outlook("Data Scientist")
    assert ds["occupation"] == "Data scientists"
    assert ds["growth_pct"] == 34.6
    assert ds["label"] == "Much faster than average"
    assert ds["period"] == "2025-35"
    assert ds["openings_per_year"] == 24_800
    programmer = bls_projections.official_outlook("Computer Programmer")
    assert programmer["growth_pct"] == -7.3 and programmer["label"] == "Projected to decline"


def test_growth_labels_compare_with_the_all_jobs_average():
    assert bls_projections.growth_label(-0.1) == "Projected to decline"
    assert bls_projections.growth_label(3.4) == "Slower than average"
    assert bls_projections.growth_label(5.0) == "About average"
    assert bls_projections.growth_label(7.0) == "Faster than average"
    assert bls_projections.growth_label(21.0) == "Much faster than average"


def test_closest_matches_are_labelled_and_unknown_jobs_get_nothing():
    assert bls_projections.official_outlook("Data Analyst")["match"] == "closest"
    assert bls_projections.official_outlook("Underwater Basket Weaver") is None
    # outside the occupation groups stored so far (sales): None, not a guess
    assert bls_projections.official_outlook("Customer Support Specialist") is None


def test_every_mapped_job_with_an_outlook_has_sane_numbers():
    for title, (growth, openings_k, education, experience) in bls_projections.PROJECTIONS.items():
        assert title in us_wages.OEWS, title  # same occupation names as the wage table
        assert -20 < growth < 60, title
        assert openings_k > 0, title
        assert education and experience, title


def test_risk_result_includes_the_official_outlook(client):
    body = client.post(
        "/api/risk/assess",
        json={
            "job_title": "Software Developer",
            "job_description": "Designs, builds, tests and maintains software applications for customers.",
        },
    ).json()
    assert body["official_outlook"]["occupation"] == "Software developers"
    assert body["official_outlook"]["growth_pct"] == 10.2
    unknown = client.post(
        "/api/risk/assess",
        json={
            "job_title": "Underwater Basket Weaver",
            "job_description": "Weaves baskets by hand from natural materials and sells them at local markets.",
        },
    ).json()
    assert unknown["official_outlook"] is None


def test_salary_map_includes_the_outlook(client):
    body = client.get("/api/salary/map", params={"role": "Registered Nurse"}).json()
    assert body["us_outlook"]["growth_pct"] == 5.6
    assert client.get("/api/salary/map", params={"role": "Underwater Basket Weaver"}).json()["us_outlook"] is None


def test_salary_negotiation_uses_the_real_engine_not_a_hard_coded_table(client):
    guide = client.get("/api/salary-negotiation/guide/Software Engineer", params={"location": "USA"}).json()
    assert guide["us_benchmark"]["occupation"] == "Software developers"
    assert guide["salary_range"]["low"] < guide["median_salary"] < guide["salary_range"]["high"]
    assert guide["median_salary"] >= 135_980  # the official US median, grown a little since May 2025
    assert guide["by_experience"] == {}  # never invented
    assert guide["confidence"] == "high"
    india = client.get("/api/salary-negotiation/guide/Software Engineer", params={"location": "India"}).json()
    assert india["median_salary"] < 0.25 * guide["median_salary"]  # the old hard-coded table said $40,000


def test_salary_negotiation_is_honest_about_unknown_places_and_jobs(client):
    nowhere = client.get("/api/salary-negotiation/guide/Accountant", params={"location": "Atlantis"}).json()
    assert "worldwide median" in nowhere["note"]
    odd = client.get("/api/salary-negotiation/guide/Underwater Basket Weaver").json()
    assert odd["confidence"] == "low" and odd["us_benchmark"] is None
