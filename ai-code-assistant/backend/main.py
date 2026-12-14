import os
from contextlib import asynccontextmanager

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from database.db import init_db
from routers import code, history


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="AI Code Assistant API",
    description="FastAPI backend for AI-powered code analysis",
    version="1.1.0",
    lifespan=lifespan,
    docs_url=None if os.getenv("ENVIRONMENT") == "production" else "/docs",
)

_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Authorization", "X-Admin-Token"],
)


# Per-IP rate limit on the expensive LLM endpoints (in-memory, single-instance).
import time
from collections import defaultdict, deque

_hits: dict[str, deque] = defaultdict(deque)


@app.middleware("http")
async def guard(request: Request, call_next):
    if request.url.path.startswith("/api/code/"):
        key = request.client.host if request.client else "unknown"
        q = _hits[key]
        now = time.monotonic()
        while q and q[0] <= now - 60:
            q.popleft()
        if len(q) >= 30:
            return JSONResponse({"detail": "rate_limited"}, status_code=429, headers={"Retry-After": "60"})
        q.append(now)
    resp = await call_next(request)
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("Content-Security-Policy", "default-src 'none'")
    resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return resp


@app.exception_handler(Exception)
async def unhandled(_req: Request, _exc: Exception):
    return JSONResponse({"detail": "Internal server error"}, status_code=500)


app.include_router(code.router, prefix="/api/code", tags=["Code Analysis"])
app.include_router(history.router, prefix="/api/history", tags=["History"])


@app.get("/")
async def root():
    return {"message": "AI Code Assistant API is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
