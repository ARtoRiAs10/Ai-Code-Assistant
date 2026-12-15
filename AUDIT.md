# AUDIT — Ai-Code-Assistant (SKILL.md Phase 0–2, architecture correction)

Detected: **Full-stack web app + LLM app** (SKILL Modules A+B+D) — Next.js
frontend (Monaco, markdown answers) + FastAPI backend (OpenRouter analysis,
heuristic+AI language detection, SQLite history).

## The architecture problem (this pass)
The repo had two structural defects the previous hardening pass left in place:

1. **Nested duplicate root**: all code lived under `ai-code-assistant/`
   inside the repo root, which itself held only docs. Clone → README points
   one level down → every path in CI/Docker/docs needs the prefix. Fixed by
   `git mv` flattening to `backend/` + `frontend/` + `docker-compose.yml` at root.
2. **God-module backend**: `services/openrouter.py` mixed pure heuristics,
   prompt strings and HTTP transport; `main.py` embedded rate-limit state as
   module globals; routers imported `database.db`/`services.…` directly and
   read env at import time (frozen API key/CORS). Untestable without
   monkeypatching globals. Fixed with a layered `app/` package (see README
   diagram): `api/` → `domain/` (pure, network-free) + `infrastructure/`
   (OpenRouter/SQLite adapters), `core/` (rate limiter, security headers),
   `config.Settings` as the single env entry point, `create_app()` factory
   for injection in tests.

## Findings closed (carried over + verified this pass)
Unbounded inputs, leaking 500s, hardcoded CORS/localhost URLs, unauthenticated
history DELETEs, no rate limit, paid-model default, zero tests — all fixed in
the earlier pass and **re-verified** here (23 tests, 90% coverage, bench
50%→100%, frontend `tsc` clean, backend Docker build passes).

## Assumptions / needs human
- Deploy env must set `OPENROUTER_API_KEY` (free key), `CORS_ORIGINS`,
  `HISTORY_ADMIN_TOKEN` — see `render.yaml` / README Deployment.
- SQLite is fine single-instance; at scale swap `HistoryRepository` for
  Postgres (interface already isolates this) and the in-memory rate limiter
  for Redis.
- Rotate any OpenRouter key ever deployed with old defaults (none found in tree/history scan).

Gates: ruff ✓ | pytest 23 ✓ (90% cov) | bench 50%→100% ✓ | frontend tsc ✓ | backend Docker build ✓
