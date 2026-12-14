# AUDIT — Ai-Code-Assistant (SKILL.md Phase 0/1)
Detected: **Full-stack web app** — FastAPI backend (OpenRouter code analysis + language detection + SQLite/aiosqlite history) and Next.js frontend (Monaco editor, react-markdown chat), in `ai-code-assistant/{backend,frontend}`.
## Baseline flaws
- Deprecated `@app.on_event`, no dotenv loading (`.env` silently ignored without `--env-file`), API key frozen at import.
- No input bounds (unbounded code/messages → cost/DoS), no rate limiting on LLM endpoints, CORS hardcoded to a stale Codespaces URL with credentials + wildcard methods/headers.
- All 500s leaked `str(e)`; history DELETEs unauthenticated; pydantic v1-style Config (deprecation).
- Frontend rewrite hardcoded `http://localhost:8000` API proxy (any deployment breaks); paid model suggested in `.env.example` despite free tier being available.
- Zero tests; `npm test`-equivalent absent; no CI.
## Fixed
Lazy key + retrying `_post_chat` (429/5xx backoff, transport-injectable for tests), free default model `openrouter/free`, schema caps, rate-limit middleware, env CORS, security headers, generic errors, lifespan startup, history delete token guard, frontend `BACKEND_URL` env rewrite + headers + standalone Dockerfile, Compose stack, CI (backend pytest/bench/Docker + frontend tsc/build), GPL-3.0.
Gates: backend pytest 7 ✓ | ruff clean ✓ | bench 50%→100% | frontend tsc+build ✓ | Docker backend build ✓ (live analyze needs your OPENROUTER_API_KEY).
Needs human: set OPENROUTER_API_KEY + CORS_ORIGINS (+ HISTORY_ADMIN_TOKEN) in deploy env; rotate any key ever committed/deployed with old defaults (none found in tree).
