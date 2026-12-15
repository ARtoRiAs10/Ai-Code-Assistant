"""Fixtures: each test gets an isolated app (temp SQLite + fake LLM). No network, no real key."""
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


class FakeLLM:
    model = "openrouter/free"

    async def detect_language_ai(self, code):
        return {"language": "python", "confidence": "high"}

    async def analyze_code(self, *, code, question, language, conversation_history=None):
        return {"answer": "Use a dict to count frequencies.", "tokens_used": 42, "model": "openrouter/free"}


@pytest.fixture()
def make_client(tmp_path):
    def _make(**overrides):
        settings = Settings(db_path=str(tmp_path / "test.db"), openrouter_api_key="test-key-not-real", **overrides)
        app = create_app(settings=settings, llm=FakeLLM())
        return TestClient(app, raise_server_exceptions=False)

    return _make


@pytest.fixture()
def client(make_client):
    with make_client() as c:
        yield c
