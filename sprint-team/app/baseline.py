"""Базова лінія: один агент виконує роботу всієї команди за один виклик."""

from google.adk import Agent
from google.adk.models.base_llm import BaseLlm
from pydantic import BaseModel

from .agents import LANGUAGE
from .schemas import Estimates, RiskReview, SprintPlan


class SoloResult(BaseModel):
    estimates: Estimates
    plan: SprintPlan
    risks: RiskReview


def build_solo_agent(model: BaseLlm | str) -> Agent:
    return Agent(
        name="solo",
        model=model,
        instruction=f"""
You are a whole Scrum team in one person. For the backlog and capacity in the request:
1) estimate EVERY story in Fibonacci story points (1, 2, 3, 5, 8, 13, 21) with a rationale;
2) select stories in priority order so that the sum of points does not exceed the
   capacity, assign each to a team member, formulate a sprint goal, list deferred ids;
3) list 2-6 delivery risks with impact Low/Medium/High and mitigations.
{LANGUAGE}
""",
        output_schema=SoloResult,
        output_key="solo",
    )
