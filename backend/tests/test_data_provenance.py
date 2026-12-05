"""Tests for the data-provenance register: the honest percentages shown on the dashboard."""
from app.services import data_provenance


def test_percentages_add_up_and_come_from_the_register():
    s = data_provenance.summary()
    shown = [r for r in data_provenance.REGISTER if not r[4]]
    assert s["items_counted"] == len(shown)
    assert s["real"] + s["derived"] + s["estimate"] == s["items_counted"]
    assert abs(s["real_pct"] + (s["real_or_derived_pct"] - s["real_pct"]) + s["estimate_pct"] - 100) < 0.2
    assert s["real_pct"] <= s["real_or_derived_pct"] <= 100


def test_hidden_estimates_are_not_counted_in_the_defaults():
    hidden = [r for r in data_provenance.REGISTER if r[4]]
    assert hidden, "Remote share and Demand index should be marked hidden by default"
    assert all(r[2] == "estimate" for r in hidden)  # only rough estimates are hidden, never real data
    s = data_provenance.summary()
    counted_items = {i["item"] for f in s["features"] for i in f["items"] if not i["hidden_by_default"]}
    assert not ({r[1] for r in hidden} & counted_items)


def test_every_row_is_complete_and_uses_a_known_status():
    for feature, item, status, source, hidden in data_provenance.REGISTER:
        assert feature and item and source
        assert status in ("real", "derived", "estimate")
        assert isinstance(hidden, bool)


def test_the_dashboard_endpoint_reports_the_same_numbers(client):
    body = client.get("/api/dashboard/data-quality").json()
    assert body == data_provenance.summary()
    assert body["real_pct"] > 0 and body["estimate_pct"] > 0  # nothing is claimed to be 100% real
    names = {f["feature"] for f in body["features"]}
    assert {"Hiring Trends", "Salary Map", "Career Copilot", "AI Risk Assessment", "Auto-Apply"} <= names
