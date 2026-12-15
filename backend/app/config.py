"""Typed, validated configuration — the ONLY place env vars are read (except tests).

Fail-fast on invalid values; secrets separated from non-secret config.
Settings are injected (create_app(settings=...)), never read at import time
by other modules — this fixes the old "frozen-at-import API key / CORS" bug.
"""
from dataclasses import dataclass
from functools import lru_cache


def _split(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


@dataclass(frozen=True)
class Settings:
    openrouter_api_key: str = ""
    ai_model: str = "openrouter/free"          # free-tier router; override with any :free model id
    frontend_url: str = "http://localhost:3000"  # HTTP-Referer sent to OpenRouter
    cors_origins: tuple[str, ...] = ("http://localhost:3000",)
    db_path: str = "./code_assistant.db"
    environment: str = "development"
    history_admin_token: str = ""
    rate_limit_per_minute: int = 30

    def __post_init__(self):
        if self.rate_limit_per_minute < 1:
            raise ValueError("rate_limit_per_minute must be >= 1")
        if not self.ai_model.strip():
            raise ValueError("ai_model must not be empty")
        if self.environment == "production" and "*" in self.cors_origins:
            raise ValueError("wildcard CORS is forbidden in production")

    @property
    def docs_enabled(self) -> bool:
        return self.environment != "production"

    @classmethod
    def from_env(cls, env=None) -> "Settings":
        import os
        e = os.environ if env is None else env
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except ImportError:
            pass
        return cls(
            openrouter_api_key=e.get("OPENROUTER_API_KEY", ""),
            ai_model=e.get("AI_MODEL", "openrouter/free"),
            frontend_url=e.get("FRONTEND_URL", "http://localhost:3000"),
            cors_origins=tuple(_split(e.get("CORS_ORIGINS", "http://localhost:3000"))),
            db_path=e.get("DB_PATH", "./code_assistant.db"),
            environment=e.get("ENVIRONMENT", "development"),
            history_admin_token=e.get("HISTORY_ADMIN_TOKEN", ""),
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings.from_env()
