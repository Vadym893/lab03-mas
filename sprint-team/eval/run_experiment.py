"""Експеримент: команда агентів проти одного агента на тих самих запитах.

uv run python -m eval.run_experiment -> eval/results.csv, eval/reports/*.md
"""

import asyncio
import csv
import json
from pathlib import Path

from app.nodes import (
    capacity_issues,
    estimate_issues,
    parse_request,
    plan_points,
    render_report,
)
from run_cli import run_once

HERE = Path(__file__).parent


def metrics(state: dict, result: dict, request: str) -> dict:
    """Детерміновані ознаки якості результату + вартість."""
    capacity, ids = parse_request(request)
    est = state.get("estimates") or {}
    plan = state.get("plan") or {}
    risks = (state.get("risks") or {}).get("risks", [])
    return {
        "stories": len(ids),
        "estimate_issues": len(estimate_issues(est, ids)),
        "capacity": capacity,
        "planned_sp": plan_points(plan, est),
        "capacity_issues": len(capacity_issues(plan, est, capacity or 0)),
        "assignees": len({s.get("assignee") for s in plan.get("selected", [])}),
        "risks": len(risks),
        "high_risks": sum(r.get("impact") == "High" for r in risks),
        "plans": state.get("plans", 1),
        "stop_reason": state.get("stop_reason", "single call"),
        "llm_calls": sum(result["llm_calls"].values()),
        "tokens": sum(result["tokens"].values()),
        "seconds": result["seconds"],
    }


async def experiment(
    team, solo, requests: list[dict], pause: float = 5.0
) -> list[dict]:
    rows = []
    (HERE / "reports").mkdir(exist_ok=True)
    for item in requests:
        for system, agent in (("team", team), ("solo", solo)):
            result = await run_once(agent, item["request"])
            state = result["state"]
            if system == "solo":
                capacity, _ = parse_request(item["request"])
                state = {**(state.get("solo") or {}), "capacity": capacity}
            rows.append(
                {
                    "id": item["id"],
                    "system": system,
                    **metrics(state, result, item["request"]),
                }
            )
            (HERE / "reports" / f"{item['id']}_{system}.md").write_text(
                render_report(state), encoding="utf-8"
            )
            (HERE / "reports" / f"{item['id']}_{system}_trace.json").write_text(
                json.dumps(result, ensure_ascii=False, indent=2, default=str),
                encoding="utf-8",
            )
            print(rows[-1], flush=True)
            await asyncio.sleep(
                pause
            )  # пауза між запусками: ліміти безкоштовного рівня
    return rows


def main() -> None:
    from google.adk.models import Gemini
    from google.genai import types

    from app.agent import MODEL, build_workflow
    from app.baseline import build_solo_agent

    model = Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=6, initial_delay=5, max_delay=60),
    )
    requests = json.loads((HERE / "requests.json").read_text(encoding="utf-8"))
    rows = asyncio.run(
        experiment(build_workflow(model), build_solo_agent(model), requests)
    )
    with open(HERE / "results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
