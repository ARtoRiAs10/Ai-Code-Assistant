import os
import tempfile

os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["OPENROUTER_API_KEY"] = "test-key-not-real"
import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(monkeypatch):
    import services.openrouter as svc

    async def fake_post(payload, api_key, transport=None, timeout=60.0):
        msgs = payload.get("messages", [])
        joined = " ".join(m.get("content", "") for m in msgs)
        if "Identify the programming language" in joined:
            return {"choices": [{"message": {"content": '{"language": "python", "confidence": "high"}'}}]}
        return {"choices": [{"message": {"content": "Use a dict to count frequencies."}}],
                "usage": {"total_tokens": 42}, "model": "openrouter/free"}

    monkeypatch.setattr(svc, "_post_chat", fake_post)
    from main import app
    with TestClient(app) as c:
        yield c
