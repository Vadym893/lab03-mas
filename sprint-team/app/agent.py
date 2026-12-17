"""Мультиагентна система «Планування спринту» на графі ADK 2.x."""

import os

from dotenv import load_dotenv
from google.adk import Workflow
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.models.base_llm import BaseLlm
from google.adk.workflow import JoinNode
from google.genai import types

from .agents import build_agents
from .nodes import capacity_check, estimate_check, gate, intake, publish, reject

load_dotenv()  # GEMINI_MODEL з .env до читання моделі
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


def build_workflow(model: BaseLlm | str) -> Workflow:
    a = build_agents(model)
    analysis = JoinNode(name="analysis")  # чекає на план і ризики
    return Workflow(
        name="sprint_team",
        max_concurrency=2,  # не більше двох агентів одночасно
        edges=[
            ("START", intake),
            (intake, {"ok": a["estimator"], "reject": reject}),
            (a["estimator"], estimate_check),
            (estimate_check, {"ok": (a["planner"], a["risk"]), "fix": a["estimator"]}),
            (a["planner"], capacity_check),
            (capacity_check, {"ok": analysis, "fix": a["planner"]}),
            (a["risk"], analysis),
            (analysis, a["scrum_master"], gate),
            (gate, {"revise": (a["planner"], a["risk"]), "publish": publish}),
        ],
    )


root_agent = build_workflow(
    Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=6, initial_delay=5, max_delay=60),
    )
)

app = App(root_agent=root_agent, name="app")
