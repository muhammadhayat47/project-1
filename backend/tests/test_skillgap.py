"""Tests for /api/skillgap — resume/JD match analysis (pasted-text path)."""

SAMPLE_RESUME = """
Jane Doe — Software Engineer
Skills: Python, SQL, React, Docker, AWS, Git, REST APIs
Built and maintained backend services in Python and FastAPI.
"""

SAMPLE_JD = """
We are looking for a Backend Engineer with strong Python, SQL, and Docker
experience. Familiarity with Kubernetes and AWS is a plus.
"""


def test_analyze_returns_match_score_and_skill_lists(client):
    res = client.post(
        "/api/skillgap/analyze",
        json={"resume_text": SAMPLE_RESUME, "job_description": SAMPLE_JD},
    )
    assert res.status_code == 200
    body = res.json()
    assert 0 <= body["match_score_pct"] <= 100
    assert isinstance(body["matched_skills"], list)
    assert isinstance(body["missing_skills"], list)
    # Python and SQL appear in both resume and JD — they should be matched, not missing.
    matched_lower = [s.lower() for s in body["matched_skills"]]
    assert "python" in matched_lower


def test_analyze_rejects_missing_fields(client):
    res = client.post("/api/skillgap/analyze", json={"resume_text": "just a resume"})
    assert res.status_code == 422


def test_analyze_handles_empty_job_description_gracefully(client):
    res = client.post(
        "/api/skillgap/analyze",
        json={"resume_text": SAMPLE_RESUME, "job_description": ""},
    )
    assert res.status_code == 200


def test_aliases_and_plurals_are_recognised():
    from app.services.skill_matcher import extract_skills

    found = extract_skills("Used JS and React, K8s, Postgres, GitHub Actions and Power-BI dashboards; designed REST APIs.")
    assert {"javascript", "react", "kubernetes", "sql", "postgresql", "ci/cd", "power bi", "data visualization", "rest api"} <= found


def test_ordinary_words_do_not_create_false_skills():
    from app.services.skill_matcher import extract_skills

    assert extract_skills("R&D budgets, ready to go live, and a go to market plan.") == set()
    assert extract_skills("I go to the gym.") == set()


def test_go_and_r_count_only_in_an_unmistakable_form():
    from app.services.skill_matcher import extract_skills

    assert {"go", "r", "python"} <= extract_skills("Skills: Python, Go, R, SQL")
    assert "go" in extract_skills("Wrote services in golang")


def test_dot_js_frameworks_do_not_count_as_plain_javascript():
    from app.services.skill_matcher import extract_skills

    found = extract_skills("Next.js and Vue.js apps")
    assert {"next.js", "vue"} <= found and "javascript" not in found


def test_skill_names_survive_line_breaks_in_pasted_resumes():
    from app.services.skill_matcher import extract_skills

    assert "machine learning" in extract_skills("Skills\nMachine\nLearning")


def test_identical_texts_match_strongly_and_unrelated_ones_do_not():
    from app.services.skill_matcher import analyze_gap

    same = analyze_gap(SAMPLE_JD, SAMPLE_JD)
    unrelated = analyze_gap(SAMPLE_RESUME, "We need a registered nurse to care for patients on a hospital ward.")
    assert same["match_score_pct"] >= 90
    assert unrelated["match_score_pct"] < 20


def test_job_text_with_no_known_skills_is_scored_on_similarity_and_says_so():
    from app.services.skill_matcher import analyze_gap

    result = analyze_gap("Careful nurse who cares for patients on the ward.", "Looking for a careful nurse to care for patients on a ward.")
    assert result["jd_skill_count"] == 0
    assert result["note"] and result["match_score_pct"] > 0
