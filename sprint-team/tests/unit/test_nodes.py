"""Модульні тести детермінованих функцій."""

from app.nodes import (
    capacity_issues,
    estimate_issues,
    parse_request,
    plan_points,
    render_report,
)
from tests.fixtures import EST, PLAN, PLAN_OVER, REQUEST, RISKS


def test_parse_request():
    assert parse_request(REQUEST) == (13, ["US-1", "US-2", "US-3", "US-4"])
    assert parse_request("без місткості US-1 US-1")[1] == ["US-1"]


def test_estimate_issues():
    assert estimate_issues(EST, ["US-1", "US-2", "US-3", "US-4"]) == []
    issues = estimate_issues(
        {"items": [*EST["items"][:3], EST["items"][0]]},
        ["US-1", "US-2", "US-3", "US-4"],
    )
    assert any("US-4" in i for i in issues) and any("Повторні" in i for i in issues)


def test_capacity_sum_rule():
    assert capacity_issues(PLAN, EST, 13) == []
    assert any(
        "15 SP перевищує місткість 13" in i for i in capacity_issues(PLAN_OVER, EST, 13)
    )
    assert plan_points(PLAN, EST) == 13


def test_points_must_match_estimate():
    tampered = {
        **PLAN,
        "selected": [{"story_id": "US-1", "points": 1, "assignee": "Олена"}],
    }
    assert any("в оцінці 5 SP" in i for i in capacity_issues(tampered, EST, 13))


def test_render_report():
    report = render_report(
        {
            "estimates": EST,
            "plan": PLAN,
            "risks": RISKS,
            "capacity": 13,
            "verdict": {"decision": "APPROVE"},
            "plans": 1,
            "stop_reason": "approved",
        }
    )
    assert "| US-3 | Нагадування | 5 | Ігор |" in report and "**High** US-3" in report


def test_story_cannot_be_selected_and_deferred():
    both = {**PLAN, "deferred": ["US-4", "US-1"]}
    assert any(
        "одночасно в спринті і серед відкладених" in i
        for i in capacity_issues(both, EST, 13)
    )
