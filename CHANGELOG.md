# Changelog
## 1.1.0 — production hardening
- Backend: lazy key handling, retrying OpenRouter client, input caps, rate limiting, env CORS, generic errors, lifespan, delete-token guard, free-model default.
- Frontend: env-based API proxy (`BACKEND_URL`), security headers, standalone Docker output.
- 7 backend tests (mocked LLM), language-detection benchmark 50%→100%, CI + Compose. GPL-3.0-or-later.
## 1.0.0
- Initial FastAPI backend + Next.js frontend.
