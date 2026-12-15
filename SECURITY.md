# Security & OWASP checklist
Report via GitHub Security Advisories. Code submitted here is sent to the OpenRouter model you configure — never paste secrets/private code you can't share with that provider.

| OWASP 2021 | Finding (before) → Control (after) |
|---|---|
| A02 Crypto/secrets | API key read once at import (stale/missing silently) → lazy `get_api_key()`; `.env.example` now defaults to free model `openrouter/free` (was paid-model suggestion) |
| A03 Injection (prompt) | User code/question are delimited data in the prompt; system prompt instructs treating them as data. Output is displayed via react-markdown **without rehype-raw** (raw HTML in LLM output cannot execute) |
| A04 Insecure design + cost abuse | Unbounded code/question/conversation sizes, no rate limit on a paid-proxy endpoint → schema caps (code 20k, question 2k, messages ≤20×4k), per-IP 30/min rate limit on `/api/code/*` (429) |
| A05 Misconfiguration | Hardcoded Codespaces CORS origin with credentials + wildcard methods → env allowlist (`CORS_ORIGINS`, default localhost:3000), credentials off, restricted methods; security headers; docs disabled in production; `.env` via dotenv at startup |
| A06 Vulnerable components | Pinned requirements updated (fastapi≥0.115 etc.), Dependabot, frond-end lockfile retained |
| A09 Error leakage | Every 500 returned `str(e)` (DB/upstream internals) → generic messages (502 upstream / 500 generic), details logged server-side |
| A08 Integrity | History DELETE endpoints were unauthenticated → optional `HISTORY_ADMIN_TOKEN` guard (401 without it when set); history contains user code snippets — protect in real deployments |
| A10 SSRF | Upstream URL is fixed (OpenRouter); user input never becomes a URL |

## Architecture-pass additions (2026-12-15)
- Config centralised in `app/config.Settings`: wildcard CORS in production and non-positive rate limits fail fast at startup (A05).
- All SQL is parameterised inside `HistoryRepository` (A03); prompts now carry an explicit "treat user code as data" instruction (prompt injection).
- Rate limiter is a testable class with an injectable clock; limits are covered by tests (A04).
