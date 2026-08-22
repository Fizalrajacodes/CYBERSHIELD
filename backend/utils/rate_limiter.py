import time
import logging
from threading import Lock
from collections import defaultdict
from flask import request, jsonify

logger = logging.getLogger("cybershield.rate_limiter")

class RateLimiter:
    def __init__(self):
        self.requests: Dict[str, list] = defaultdict(list)
        self.lock = Lock()

    def is_allowed(self, key: str, limit: int, window: int) -> tuple:
        now = time.time()
        with self.lock:
            self.requests[key] = [t for t in self.requests[key] if now - t < window]
            if len(self.requests[key]) >= limit:
                return False, 0
            self.requests[key].append(now)
            remaining = limit - len(self.requests[key])
            return True, remaining

    def get_reset_time(self, key: str, window: int) -> float:
        now = time.time()
        with self.lock:
            request_times = self.requests.get(key, [])
            if not request_times:
                return 0
            oldest_in_window = min((t for t in request_times if now - t < window), default=now)
            return oldest_in_window + window - now

rate_limiter = RateLimiter()

def rate_limit(limit: int = 100, window: int = 3600):
    def decorator(f):
        def wrapper(*args, **kwargs):
            client_ip = request.remote_addr or "unknown"
            key = f"{client_ip}:{request.path}"
            allowed, remaining = rate_limiter.is_allowed(key, limit, window)
            if not allowed:
                reset_in = rate_limiter.get_reset_time(key, window)
                return jsonify({
                    "error": "Rate limit exceeded",
                    "retry_after": int(reset_in)
                }), 429
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator
