"""Security utilities: per-IP rate limiting, key checks, and safe error sanitization."""

from collections import defaultdict, deque
import re
import threading
import time

from fastapi import Request


class RateLimiter:
    """Thread-safe sliding-window per-IP rate limiter."""

    def __init__(self, max_requests: int = 20, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, client_ip: str) -> bool:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            q = self._hits[client_ip]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= self.max_requests:
                return False
            q.append(now)
            return True

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "").strip()
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def is_api_key_configured(api_key: str | None) -> bool:
    if not api_key:
        return False
    cleaned = api_key.strip()
    if not cleaned or cleaned.startswith("your_") or cleaned == "REPLACE_ME":
        return False
    return True


_SECRET_PATTERNS = (
    re.compile(r"AIza[0-9A-Za-z\-_]{10,}"),
    re.compile(r"Bearer\s+[0-9A-Za-z\-_\.]{10,}", re.IGNORECASE),
    re.compile(r"sk-[0-9A-Za-z\-_]{10,}"),
)


def sanitize_error_message(message: str, max_len: int = 180) -> str:
    """Return a single-line, secret-free error message."""
    line = (message or "").strip().splitlines()[0] if message else ""
    for pat in _SECRET_PATTERNS:
        line = pat.sub("[REDACTED]", line)
    if len(line) > max_len:
        return line[: max_len - 3] + "..."
    return line
