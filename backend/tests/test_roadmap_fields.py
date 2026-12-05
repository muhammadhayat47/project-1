"""Tests for the curated, field-specific roadmaps."""
from app.services import roadmap_service
from app.utils.taxonomy import JOB_TITLES


def test_every_job_title_has_its_own_curated_roadmap():
    missing = [t for t in JOB_TITLES if not roadmap_service.find_field(t)[1]]
    assert missing == []


def test_fields_are_complete_and_roles_are_not_shared():
    seen: dict[str, str] = {}
    for f in roadmap_service.ALL_FIELDS:
        for key in ("label", "project", "capstone"):
            assert f[key].strip(), f"{f['key']} has an empty {key}"
        assert f["roles"] and f["skills"] and f["found"] and f["interview"] and f["creds"]
        for part in ("c1", "c2"):
            focus, tasks = f[part]
            assert focus.strip() and len(tasks) >= 2, f"{f['key']} {part} is too thin"
        for role in f["roles"]:
            assert role not in seen, f"{role} appears in both {seen[role]} and {f['key']}"
            seen[role] = f["key"]


def test_roadmap_has_seven_blocks_with_tasks_and_milestones():
    for title in ("Data Scientist", "Registered Nurse", "Accountant", "Civil Engineer"):
        road = roadmap_service._template_roadmap(None, title, [], 10)
        assert len(road["weeks"]) == 7
        for week in road["weeks"]:
            assert week["tasks"] and week["milestone"]
        assert road["field"] and road["resources"]


def test_roadmaps_differ_by_field():
    nurse = roadmap_service._template_roadmap(None, "Registered Nurse", [], 10)
    data = roadmap_service._template_roadmap(None, "Data Scientist", [], 10)
    nurse_text = " ".join(t for w in nurse["weeks"] for t in w["tasks"]).lower()
    data_text = " ".join(t for w in data["weeks"] for t in w["tasks"]).lower()
    assert "medication" in nurse_text and "python" not in nurse_text
    assert "pandas" in data_text and "medication" not in data_text


def test_seniority_in_the_title_still_finds_the_field():
    fld, exact = roadmap_service.find_field("Senior Data Scientist")
    assert exact and fld["label"] == "Data science"


def test_close_but_unlisted_role_is_matched_and_labelled_as_closest():
    fld, exact = roadmap_service.find_field("Cloud Developer")
    assert not exact and "cloud" in fld["label"].lower()
    road = roadmap_service._template_roadmap(None, "Cloud Developer", [], 10)
    assert "closest field" in road["summary"]


def test_unknown_role_falls_back_to_the_generic_roadmap():
    road = roadmap_service._template_roadmap(None, "Underwater Basket Weaver", [], 10)
    assert road["field"] is None and road["resources"] == []
    assert len(road["weeks"]) > 0


def test_known_skills_personalise_the_plan_and_low_hours_are_flagged():
    road = roadmap_service._template_roadmap(None, "Data Scientist", ["python", "sql"], 4)
    first_week = " ".join(road["weeks"][0]["tasks"]).lower()
    assert "you already list python, sql" in first_week
    assert "longer than 90 days" in road["summary"]


def test_api_returns_field_and_resources(client):
    body = client.post(
        "/api/copilot/roadmap",
        json={"target_role": "Data Scientist", "known_skills": ["python"], "weekly_hours": 10},
    ).json()
    assert body["field"] == "Data science"
    assert body["resources"]
