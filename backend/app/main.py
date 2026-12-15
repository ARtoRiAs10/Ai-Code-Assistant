"""App factory. `create_app(settings)` builds a fully-wired app, so tests can
inject a temp DB + fake LLM instead of monkeypatching module globals."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routers import code, history
from app.config import Settings
from app.core.middleware import RateLimiter, add_security_headers
from app.infrastructure.db import HistoryRepository
from app.infrastructure.llm import OpenRouterClient

log = logging.getLogger("ai-code-assistant")


def create_app(settings: Settings | None = None, llm: OpenRouterClient | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    repository = HistoryRepository(settings.db_path)
    llm = llm or OpenRouterClient(api_key=settings.openrouter_api_key, model=settings.ai_model, referer=settings.frontend_url)
    limiter = RateLimiter(settings.rate_limit_per_minute)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        await repository.init()
        yield

    app = FastAPI(title="AI Code Assistant API", version="2.0.0", lifespan=lifespan,
                  docs_url="/docs" if settings.docs_enabled else None)
    app.state.settings, app.state.repository, app.state.llm = settings, repository, llm
    app.add_middleware(CORSMiddleware, allow_origins=list(settings.cors_origins), allow_credentials=False,
                       allow_methods=["GET", "POST", "DELETE"], allow_headers=["Content-Type", "Authorization", "X-Admin-Token"])

    @app.middleware("http")
    async def guard(request: Request, call_next):
        if request.url.path.startswith("/api/code/"):
            key = request.client.host if request.client else "unknown"
            if not limiter.allow(key):
                return add_security_headers(JSONResponse({"detail": "rate_limited"}, status_code=429, headers={"Retry-After": "60"}))
        return add_security_headers(await call_next(request))

    @app.exception_handler(Exception)
    async def unhandled(_req: Request, exc: Exception):
        log.exception("unhandled error: %s", exc)
        return JSONResponse({"detail": "Internal server error"}, status_code=500)

    app.include_router(code.router, prefix="/api/code", tags=["Code Analysis"])
    app.include_router(history.router, prefix="/api/history", tags=["History"])

    @app.get("/")
    async def root():
        return {"message": "AI Code Assistant API is running"}

    @app.get("/health")
    async def health():
        return {"status": "healthy"}

    return app
