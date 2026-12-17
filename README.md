# lab03-mas — ЛР 3, варіант 8 «Планування спринту»

Мультиагентна система на графі Google ADK 2.x: `estimator`, `capacity_planner`, `risk_analyst` → `scrum_master`.

```
START → intake ──reject──► reject
          │ ok
          ▼
      estimator ◄──fix── estimate_check (кожна історія оцінена числом Фібоначчі; ≤ 2 спроби)
                              │ ok
              ┌───────────────┴───────────────┐  (паралельно, max_concurrency=2)
              ▼                               ▼
      capacity_planner ◄─fix─ capacity_check  risk_analyst
                              │ ok (Σ SP ≤ місткість)      │
                              └──────► analysis (JoinNode) ◄┘
                                          │
                                     scrum_master
                                          │
                                        gate ──revise──► (capacity_planner, risk_analyst)  ≤ MAX_PLANS = 3
                                          │ publish
                                       publish → план спринту (Markdown)
```

Обов'язкова детермінована перевірка варіанта — `capacity_check`: сума story points обраних історій не перевищує місткість команди, бали збігаються з оцінками, кожна історія має виконавця.

| Файл | Зміст |
|---|---|
| `app/schemas.py` | Estimates, SprintPlan, RiskReview, Verdict (Pydantic) |
| `app/agents.py` | 4 LLM-агенти, `build_agents(model)` |
| `app/nodes.py` | intake, estimate_check, capacity_check, gate, publish, render_report |
| `app/agent.py` | `build_workflow(model)`, граф Workflow |
| `app/baseline.py` | один агент з тією самою схемою |
| `run_cli.py`, `eval/` | запуск з термінала, експеримент на 5 беклогах |
| `tests/unit` | 12 тестів з підмінною моделлю (щасливий шлях, цикл, межа циклу, повернення плану понад місткість, повернення неповних оцінок, відхилення запиту без LLM, детерміновані функції) |

## Запуск
```bash
cd ~/ai-agents/lab03-mas && git init && git add -A && git commit -m "Lab 03: skeleton"
cd sprint-team && agents-cli install && nano .env   # GEMINI_API_KEY
cd .. && bash run_lab3.sh                            # ≈10-15 хв
cd sprint-team && agents-cli playground              # знімок екрана: запит з eval/R1.txt, панель подій
```
Формат запиту: рядок `Місткість команди: N story points`, учасники команди, історії рядками `- US-1 (пріоритет) опис`.

## Фінальний коміт
```bash
git status && git add -A && git commit -m "Lab 03: multi-agent workflow with ADK 2.x"
```
