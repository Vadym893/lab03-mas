#!/usr/bin/env bash
# Усі справжні запуски ЛР 3. Запуск з кореня lab03-mas (WSL Ubuntu):  bash run_lab3.sh
# Перед запуском: ключ у sprint-team/.env (GEMINI_API_KEY=...).
set -u
cd "$(dirname "$0")/sprint-team"
R="../results"; mkdir -p "$R"

echo "== 1. Тести з підмінною моделлю" | tee "$R/01_pytest_unit.txt"
uv run pytest -v tests/unit 2>&1 | tee -a "$R/01_pytest_unit.txt"

echo "== 2. Справжній запуск 1 (R1, 20 SP)" > "$R/02_run_R1.txt"
uv run python run_cli.py @eval/R1.txt 2>&1 | tee -a "$R/02_run_R1.txt"
sleep 10
echo "== 3. Справжній запуск 2 (R3, 30 SP, 7 історій)" > "$R/03_run_R3.txt"
uv run python run_cli.py @eval/R3.txt 2>&1 | tee -a "$R/03_run_R3.txt"
sleep 10

echo "== 4. Експеримент: команда проти одного агента (5 запитів)" > "$R/04_experiment.txt"
uv run python -m eval.run_experiment 2>&1 | tee -a "$R/04_experiment.txt"
cp eval/results.csv "$R/04_results.csv"; cp -r eval/reports "$R/04_reports"

echo "== 5. Lint і інтеграційний тест" > "$R/05_lint_tests.txt"
(agents-cli lint && uv run pytest tests/integration -v) 2>&1 | tee -a "$R/05_lint_tests.txt"
cp -r runs "$R/runs" 2>/dev/null

cd .. && git status 2>&1 | tee "$R/06_git_status.txt"
echo -e "\nГотово. Надішліть папку results/. Знімок екрана Playground зробіть окремо (agents-cli playground, запит з eval/R1.txt)."
