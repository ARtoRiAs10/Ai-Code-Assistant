import pytest

from app.config import Settings
from app.core.middleware import RateLimiter


def test_settings_defaults_to_free_model():
    assert Settings().ai_model == "openrouter/free"

def test_settings_reject_wildcard_cors_in_production():
    with pytest.raises(ValueError):
        Settings(environment="production", cors_origins=("*",))

def test_settings_reject_nonpositive_rate_limit():
    with pytest.raises(ValueError):
        Settings(rate_limit_per_minute=0)

def test_settings_from_env(monkeypatch):
    monkeypatch.setenv("AI_MODEL", "some/model:free")
    monkeypatch.setenv("CORS_ORIGINS", "https://a.example, https://b.example")
    s = Settings.from_env()
    assert s.ai_model == "some/model:free"
    assert s.cors_origins == ("https://a.example", "https://b.example")

def test_rate_limiter_blocks_after_limit():
    t = [0.0]
    rl = RateLimiter(limit_per_minute=2, clock=lambda: t[0])
    assert rl.allow("1.2.3.4") and rl.allow("1.2.3.4") and not rl.allow("1.2.3.4")
    assert rl.allow("5.6.7.8")            # other IP unaffected
    t[0] += 61
    assert rl.allow("1.2.3.4")            # window slid
