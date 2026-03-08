from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import code, history
from database.db import init_db

app = FastAPI(
    title="AI Code Assistant API",
    description="FastAPI backend for AI-powered code analysis",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://sturdy-space-adventure-r96jrjxg7p9fw65-3000.app.github.dev"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    await init_db()

app.include_router(code.router, prefix="/api/code", tags=["Code Analysis"])
app.include_router(history.router, prefix="/api/history", tags=["History"])

@app.get("/")
async def root():
    return {"message": "AI Code Assistant API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
