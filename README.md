# Job Hunter (LangGraph)

Pet-project на LangGraph: анализ вакансии и резюме, оценка совпадения, генерация сопроводительного письма и summary с циклом самопроверки.

## MVP
- Парсинг вакансии в требования..
- Парсинг резюме в навыки и опыт.
- Match score (0-100) + gap analysis.
- Генерация:
  - tailored summary
  - cover letter
- Узел-критик:
  - если `critic_score < 7`, перегенерация (до `max_iterations`).

## Tech stack
- Python 3.11+
- LangGraph
- LangChain
- OpenAI (через `langchain-openai`)
- Pytest

## Project structure
- `src/job_hunter/state.py` — единый state графа.
- `src/job_hunter/graph.py` — сборка графа и условные переходы.
- `src/job_hunter/nodes/` — шаги графа.
- `src/job_hunter/tools/` — утилиты (I/O, scoring).
- `src/job_hunter/cli.py` — запуск из терминала.
- `data/input/` — входные `cv.md`, `job_posting.md`.
- `data/output/` — артефакты (`report.json`, `cover_letter.md`, `tailored_summary.md`).

## Setup
```bash
pip install -e .[dev]
