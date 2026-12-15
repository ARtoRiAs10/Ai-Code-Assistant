# AI Code Assistant

Chat with your code: paste a snippet, ask a question, get an analysis (bugs, fixes, best practices) from a **free-tier OpenRouter model**. Heuristic + AI language detection, multi-turn conversations, SQLite history. Next.js frontend (Monaco editor, markdown answers) + FastAPI backend in a corrected layered architecture.

## Quick start
```bash
cp backend/.env.example backend/.env   # set OPENROUTER_API_KEY (free key: https://openrouter.ai/keys)
docker compose up --build              # frontend :3000 · backend :8000/docs
# Dev mode (no Docker):
cd backend && pip install -r requirements.txt && uvicorn main:app --port 8000
cd ../frontend && npm ci && npm run dev
```

## Tests, benchmarks, gates
```bash
cd backend && pip install -r requirements-dev.txt
ruff check . && python -m pytest -q --cov=app   # 23 tests: unit + integration + BDD (Gherkin)
python benchmarks/bench.py                      # accuracy + latency, no network/key needed
cd ../frontend && npx tsc --noEmit && npm run build
```

## Benchmark results (measured, reproducible — full method in [BENCHMARKS.md](BENCHMARKS.md))
| Metric | Before | After | Improvement |
|---|---|---|---|
| Language-detection accuracy (8-snippet golden set) | 50% (4/8) | **100% (8/8)** | **+50 pp** |
| Detector latency | 0.001 ms/op | 0.037 ms/op | +0.036 ms/op (negligible next to multi-second LLM calls) |
| Backend tests | 0 (7 before this pass) | **23 passing** | TDD unit + integration + BDD |
| Backend coverage of `app/` | — | **90%** | new |

## What improved — X improved Y by doing Z
| X (before) | Improved Y (after) | By doing Z |
|---|---|---|
| Code nested in `ai-code-assistant/` sub-repo, docs-only root | Clone-and-run at repo root | `git mv` flattening to `backend/` + `frontend/` + root `docker-compose.yml`, CI paths updated |
| God-module `services/openrouter.py` (heuristics + prompts + HTTP in one file) | Testable pure domain logic | Splitting into `app/domain/` (detection, prompts — zero I/O) and `app/infrastructure/` (OpenRouter/SQLite adapters) |
| Env read at import time (frozen key/CORS), global rate-limit state in `main.py` | Injected, validated configuration | `app/config.Settings` (single env entry point, fail-fast) + `create_app()` factory + `RateLimiter` class with injectable clock |
| Routers coupled to concrete SQL/HTTP modules | Routers depend on interfaces | `HistoryRepository` + `OpenRouterClient` injected via `app/api/deps.py`; tests use fakes/`MockTransport`, zero network |
| 7 tests, monkeypatching module globals | **23 tests, 90% coverage** | Unit (language/config/rate-limit/LLM-client) + integration (API incl. 429) + BDD Gherkin scenarios in `tests/bdd/` |
| First-match language detection (50%) | Scored detection (**100%**) | Pattern-count scoring per language; baseline kept as `baseline_first_match` so the gain stays bench-measured |
| Unbounded LLM endpoints, leaking errors | Capped, rate-limited, generic errors | Schema bounds, per-IP rate limit, 502/500 generic details, prompt-injection wording in system prompt |

## Architecture (corrected)
Dependencies point inward only: `api → domain + infrastructure`; `core` holds cross-cutting middleware; `config` is read in exactly one place.
```mermaid
flowchart LR
  FE[Next.js + Monaco<br/>frontend/] -->|/api rewrite via BACKEND_URL| API["app/api/ routers + deps"]
  API --> DOM["app/domain/<br/>detect_language, prompts (pure)"]
  API --> INF["app/infrastructure/<br/>OpenRouterClient · HistoryRepository"]
  INF --> OR[OpenRouter<br/>openrouter/free by default]
  INF --> DB[(SQLite history)]
  CORE["app/core/ rate-limit + security headers"] -.-> API
  CFG["app/config.Settings (env, validated)"] -.-> API
```
Layout: `backend/app/{api,core,domain,infrastructure}`, `backend/main.py` is a 4-line entry point, `frontend/` unchanged in behaviour.

## Deployment (best-fit platform configured)
- **All-in-one:** `docker compose up --build` (root `docker-compose.yml`, healthchecked, read-only containers).
- **Render (configured):** `render.yaml` at root defines backend + frontend as Docker web services (`/health` check, `AI_MODEL=openrouter/free`, secrets via `sync:false` — set `OPENROUTER_API_KEY`, `CORS_ORIGINS`, `HISTORY_ADMIN_TOKEN` in the Render dashboard).
- **Split:** frontend on Vercel (`BACKEND_URL` → backend URL), backend on any container host with the same env vars.
Verified locally: backend pytest/ruff/bench, frontend `tsc`, backend Docker build. A live LLM call needs your free OpenRouter key.

## Docs & license
[AUDIT.md](AUDIT.md) (architecture findings) · [BENCHMARKS.md](BENCHMARKS.md) · [SECURITY.md](SECURITY.md) (OWASP checklist) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md)
License: **GPL-3.0-or-later** (see [LICENSE](LICENSE)).
