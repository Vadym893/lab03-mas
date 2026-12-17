"""Експеримент на підмінній моделі: обидві системи дають метрики без API."""

import asyncio

from app.agent import build_workflow
from app.baseline import build_solo_agent
from eval.run_experiment import experiment
from tests.fixtures import APPROVE, EST, MARK, PLAN, REQUEST, RISKS
from tests.scripted import ScriptedLlm


def test_experiment_rows(tmp_path, monkeypatch):
    import eval.run_experiment as ex

    monkeypatch.setattr(ex, "HERE", tmp_path)
    team = ScriptedLlm(
        model="s",
        script={
            MARK["est"]: [EST],
            MARK["plan"]: [PLAN],
            MARK["risk"]: [RISKS],
            MARK["sm"]: [APPROVE],
        },
    )
    solo = ScriptedLlm(
        model="s",
        script={"whole Scrum team": [{"estimates": EST, "plan": PLAN, "risks": RISKS}]},
    )
    rows = asyncio.run(
        experiment(
            build_workflow(team),
            build_solo_agent(solo),
            [{"id": "T1", "request": REQUEST}],
            pause=0,
        )
    )
    by = {r["system"]: r for r in rows}
    assert by["team"]["llm_calls"] == 4 and by["solo"]["llm_calls"] == 1
    assert by["team"]["planned_sp"] == by["solo"]["planned_sp"] == 13
    assert by["solo"]["capacity_issues"] == 0
