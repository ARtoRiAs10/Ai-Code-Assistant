# AI Code Assistant

Chat with your code: paste a snippet, ask a question, get an analysis (bugs, fixes, best practices) from a free-tier OpenRouter model. Includes heuristic+AI language detection, multi-turn conversations, and SQLite history. Next.js frontend (Monaco editor, markdown answers) + FastAPI backend.

## Quick start
```bash
# Full stack
cd ai-code-assistant && cp backend/.env.example backend/.env   # set OPENROUTER_API_KEY (free key)
docker compose up --build        # frontend :3000 · backend :8000
# Dev mode
cd backend && pip install -r requirements.txt && uvicorn main:app --port 8000
cd ../frontend && npm ci && npm run dev
```

## Tests & benchmarks
```bash
cd backend && pip install -r requirements-dev.txt && ruff check . && python -m pytest -q && python benchmarks/bench.py
cd ../frontend && npx tsc --noEmit && npm run build
```

## Benchmark results (before → after)
Language detection on 8 labelled snippets; baseline = first-match scan. Full method: [BENCHMARKS.md](BENCHMARKS.md).

| Metric | Before | After | Improvement |
|---|---|---|---|
| Detection accuracy | 50% (4/8) | **100% (8/8)** | **+50 pp** |
| Backend tests | 0 | **7 passing** | new |
| Frontend typecheck/build | untested | **clean** | new |

## What improved — X improved Y by doing Z
| X (before) | Improved Y (after) | By doing Z |
|---|---|---|
| First-match detection (50%) | **Scored detection (100%)** | Pattern-count scoring per language (dict-order first-match mislabels go/rust/java/bash) — pre-existing heuristic, now tested+benchmarked |
| Unbounded LLM endpoints, leaking errors | Capped, rate-limited, generic errors | Schema bounds, 30/min/IP limit, 502/500 generic details |
| Frozen-at-import API key, dead `.env` | Lazy env + dotenv | `get_api_key()` per call; `load_dotenv()` at startup; retry/backoff on 429/5xx |
| Hardcoded localhost/Codespaces URLs | Deployable anywhere | `BACKEND_URL` proxy env, `CORS_ORIGINS` allowlist, Compose stack |

## Architecture
```mermaid
flowchart LR
  FE[Next.js + Monaco] -->|/api rewrite (BACKEND_URL)| BE[FastAPI]
  BE -->|free model| OR[OpenRouter]
  BE --> DB[(SQLite history)]
  FE -->|markdown answers| U[User]
```

## Deployment
Best fit: **Docker Compose** (frontend+backend, included) or split — frontend on Vercel (`BACKEND_URL` → backend URL), backend on any container host with `OPENROUTER_API_KEY`, `CORS_ORIGINS`, `HISTORY_ADMIN_TOKEN` set in its env. Verified locally: backend pytest/ruff, frontend tsc/build, backend Docker build.

## Docs & license
[AUDIT.md](AUDIT.md) · [BENCHMARKS.md](BENCHMARKS.md) · [SECURITY.md](SECURITY.md) (OWASP) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md)
License: **GPL-3.0-or-later** (see [LICENSE](LICENSE)).
