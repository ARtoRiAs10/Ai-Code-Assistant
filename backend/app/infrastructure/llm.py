"""OpenRouter adapter. The only module that talks to the LLM provider.

- Model id comes from Settings (default free-tier `openrouter/free`).
- Bounded retries with exponential backoff on 429/5xx (free-tier rate limits).
- Transport is injectable, so tests never touch the network.
- Failures surface as LLMUpstreamError; routers map them to a generic 502
  (OWASP A09: upstream internals never leak to clients).
"""
import asyncio
import json

import httpx

from app.domain.language import detect_language
from app.domain.prompts import build_detect_prompt, build_system_prompt, build_user_message

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


class LLMUpstreamError(RuntimeError):
    pass


class LLMConfigError(ValueError):
    pass


class OpenRouterClient:
    def __init__(self, *, api_key: str, model: str, referer: str, transport=None, timeout: float = 60.0):
        self._api_key, self.model, self._referer = api_key, model, referer
        self._transport, self._timeout = transport, timeout

    async def _post_chat(self, payload: dict, timeout: float | None = None) -> dict:
        if not self._api_key:
            raise LLMConfigError("OPENROUTER_API_KEY environment variable is not set")
        last: Exception | None = None
        for attempt in range(3):
            try:
                async with httpx.AsyncClient(timeout=timeout or self._timeout, transport=self._transport) as client:
                    resp = await client.post(
                        f"{OPENROUTER_BASE_URL}/chat/completions",
                        headers={"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json",
                                 "HTTP-Referer": self._referer, "X-Title": "AI Code Assistant"},
                        json=payload,
                    )
                if resp.status_code == 429 or resp.status_code >= 500:
                    last = httpx.HTTPStatusError("retryable upstream", request=resp.request, response=resp)
                    await asyncio.sleep(min(2.0, 0.5 * 2**attempt)); continue
                resp.raise_for_status()
                return resp.json()
            except httpx.HTTPError as exc:
                last = exc
                if attempt >= 2:
                    break
                await asyncio.sleep(min(2.0, 0.5 * 2**attempt))
        raise LLMUpstreamError(f"OpenRouter request failed: {last}")

    async def analyze_code(self, *, code, question, language, conversation_history=None) -> dict:
        messages = [{"role": "system", "content": build_system_prompt(language)}]
        messages += list(conversation_history or [])
        messages.append({"role": "user", "content": build_user_message(code, question, language)})
        data = await self._post_chat({"model": self.model, "messages": messages, "max_tokens": 2048, "temperature": 0.2})
        return {"answer": data["choices"][0]["message"]["content"],
                "tokens_used": data.get("usage", {}).get("total_tokens"),
                "model": data.get("model", self.model)}

    async def detect_language_ai(self, code: str) -> dict:
        if not self._api_key:
            return {"language": detect_language(code), "confidence": "medium"}
        try:
            data = await self._post_chat(
                {"model": self.model,
                 "messages": [{"role": "user", "content": build_detect_prompt(code)}],
                 "max_tokens": 50, "temperature": 0}, timeout=30.0)
            raw = data["choices"][0]["message"]["content"].replace("```json", "").replace("```", "").strip()
            result = json.loads(raw)
            return {"language": str(result.get("language", "unknown")), "confidence": str(result.get("confidence", "low"))}
        except (ValueError, TypeError, KeyError, LLMUpstreamError, httpx.HTTPError):
            return {"language": detect_language(code), "confidence": "medium"}
