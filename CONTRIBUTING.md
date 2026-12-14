# Contributing (GPL-3.0-or-later)
Backend: `cd ai-code-assistant/backend && pip install -r requirements.txt -r requirements-dev.txt && ruff check . && python -m pytest -q && python benchmarks/bench.py`
Frontend: `cd ai-code-assistant/frontend && npm ci && npx tsc --noEmit && npm run build`
Full stack: `docker compose up` from `ai-code-assistant/` (set OPENROUTER_API_KEY first). Never commit `.env`/keys or user code snippets beyond test fixtures.
