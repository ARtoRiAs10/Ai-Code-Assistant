"""OpenRouter adapter tests with httpx.MockTransport — no network, no real key."""
import asyncio
import json

import httpx

from app.infrastructure.llm import LLMConfigError, OpenRouterClient


def _client(handler):
    return OpenRouterClient(api_key="test-key", model="openrouter/free",
                            referer="http://localhost:3000", transport=httpx.MockTransport(handler))


def test_analyze_parses_response_and_pins_free_model():
    seen = {}

    def handler(request):
        seen.update(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": "answer!"}}],
                                         "usage": {"total_tokens": 7}, "model": "openrouter/free"})

    out = asyncio.run(_client(handler).analyze_code(code="x=1", question="q?", language="python"))
    assert out["answer"] == "answer!" and out["tokens_used"] == 7
    assert seen["model"] == "openrouter/free"


def test_missing_key_is_config_error_not_network_call():
    c = OpenRouterClient(api_key="", model="openrouter/free", referer="http://x")
    try:
        asyncio.run(c.analyze_code(code="x", question="q", language="python"))
        raise AssertionError("expected LLMConfigError")
    except LLMConfigError:
        pass


def test_detect_language_ai_parses_json_and_falls_back():
    def handler(request):
        return httpx.Response(200, json={"choices": [{"message": {"content": '{"language": "go", "confidence": "high"}'}}]})

    out = asyncio.run(_client(handler).detect_language_ai("package main"))
    assert out == {"language": "go", "confidence": "high"}
    # unparseable model output -> heuristic fallback, never raises
    bad = _client(lambda r: httpx.Response(200, json={"choices": [{"message": {"content": "not json"}}]}))
    assert asyncio.run(bad.detect_language_ai("def f():\n    print(1)"))["language"] == "python"
