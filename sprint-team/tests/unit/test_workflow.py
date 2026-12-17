"""Тести оркестрації графа на підмінній моделі."""

import asyncio

from app.agent import build_workflow
from app.nodes import MAX_PLANS
from run_cli import run_once
from tests.fixtures import (
    APPROVE,
    EST,
    EST_MISSING,
    MARK,
    PLAN,
    PLAN_OVER,
    REQUEST,
    REVISE,
    RISKS,
)
from tests.scripted import ScriptedLlm


def run(script, request=REQUEST):
    model = ScriptedLlm(model="scripted", script=script)
    return asyncio.run(run_once(build_workflow(model), request)), model


def test_approved_on_first_round():
    result, model = run(
        {
            MARK["est"]: [EST],
            MARK["plan"]: [PLAN],
            MARK["risk"]: [RISKS],
            MARK["sm"]: [APPROVE],
        }
    )
    state = result["state"]
    assert state["stop_reason"] == "approved" and state["plans"] == 1
    assert "13 SP з 13 SP" in state["report"]
    assert sorted(model.calls) == sorted(MARK.values())


def test_revise_loop_then_approve():
    result, model = run(
        {
            MARK["est"]: [EST],
            MARK["plan"]: [PLAN, PLAN],
            MARK["risk"]: [RISKS],
            MARK["sm"]: [REVISE, APPROVE],
        }
    )
    assert (
        result["state"]["plans"] == 2 and result["state"]["stop_reason"] == "approved"
    )
    assert model.calls.count(MARK["plan"]) == 2
    assert (
        model.calls.count(MARK["risk"]) == 2
    )  # гілка ризиків перезапускається разом з планом


def test_loop_is_bounded():
    result, model = run(
        {
            MARK["est"]: [EST],
            MARK["plan"]: [PLAN],
            MARK["risk"]: [RISKS],
            MARK["sm"]: [REVISE],
        }
    )
    assert result["state"]["stop_reason"] == "max_plans"
    assert model.calls.count(MARK["sm"]) == MAX_PLANS


def test_over_capacity_plan_goes_back_without_scrum_master():
    result, model = run(
        {
            MARK["est"]: [EST],
            MARK["plan"]: [PLAN_OVER, PLAN],
            MARK["risk"]: [RISKS],
            MARK["sm"]: [APPROVE],
        }
    )
    assert model.calls.count(MARK["plan"]) == 2
    assert model.calls.count(MARK["sm"]) == 1
    assert "перевищує місткість" in result["state"]["plan_feedback"]
    assert result["state"]["stop_reason"] == "approved"


def test_incomplete_estimates_return_to_estimator():
    result, model = run(
        {
            MARK["est"]: [EST_MISSING, EST],
            MARK["plan"]: [PLAN],
            MARK["risk"]: [RISKS],
            MARK["sm"]: [APPROVE],
        }
    )
    assert model.calls[:2] == [MARK["est"], MARK["est"]]
    assert result["state"]["stop_reason"] == "approved"


def test_request_without_capacity_is_rejected_without_llm():
    model = ScriptedLlm(model="scripted", script={})
    result = asyncio.run(run_once(build_workflow(model), "- US-1 вхід\n- US-2 картки"))
    assert model.calls == []
    assert any("Запит відхилено" in r["text"] for r in result["trace"])


def test_over_capacity_after_last_plan_is_not_approved():
    result, _model = run(
        {
            MARK["est"]: [EST],
            MARK["plan"]: [PLAN_OVER],
            MARK["risk"]: [RISKS],
            MARK["sm"]: [APPROVE],
        }
    )
    assert result["state"]["stop_reason"] == "capacity_violation"
    assert "Порушення місткості" in result["state"]["report"]
