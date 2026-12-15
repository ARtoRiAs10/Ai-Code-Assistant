# Changelog

## 2.0.0 — architecture correction
- Flattened repo: `ai-code-assistant/{backend,frontend}` → root `backend/` + `frontend/` (git mv, history preserved).
- Backend restructured into layered `app/` package: `api/` (routers/deps), `domain/` (pure language detection + prompts), `infrastructure/` (`OpenRouterClient`, `HistoryRepository`), `core/` (rate limiter, security headers), `config.Settings` (single validated env entry point), `create_app()` factory. Old `services/`, `routers/`, `database/`, `models/` top-level modules removed.
- Behaviour preserved; prompts gain explicit prompt-injection wording.
- Tests: 7 → **23** (unit + integration + pytest-bdd Gherkin scenarios + MockTransport LLM-client tests), coverage 90%.
- Deploy: root `docker-compose.yml` (already the composition) + `render.yaml` (backend+frontend Docker web services, `/health` check, secrets via sync:false).
- Benchmarks: detection 50%→100% (+50 pp) re-measured; latency honestly recorded (+0.036 ms/op).

## 1.1.0
- Production hardening: input caps, rate limiting, generic errors, security headers, free-model default, CI, GPL-3.0.
