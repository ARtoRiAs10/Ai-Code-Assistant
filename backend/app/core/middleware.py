"""Cross-cutting HTTP middleware: per-IP rate limiting + security headers.

RateLimiter is a small testable class (monotonic clock injectable) instead of
module-global state buried in main.py, as before.
"""
import time
from collections import defaultdict, deque

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": "default-src 'none'",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
}


class RateLimiter:
    def __init__(self, limit_per_minute: int = 30, window_seconds: float = 60.0, clock=time.monotonic):
        self.limit, self.window, self._clock = limit_per_minute, window_seconds, clock
        self._hits: dict[str, deque] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now, q = self._clock(), self._hits[key]
        while q and q[0] <= now - self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True


def add_security_headers(response):
    for k, v in SECURITY_HEADERS.items():
        response.headers.setdefault(k, v)
    return response
