"""Basic fixed-window rate limiter on top of Redis INCR/EXPIRE, per spec
Section 8. Reuses the same Redis instance Celery already needs, rather than
adding another moving part.

If REDIS_URL isn't configured (e.g. local dev before Upstash is wired up),
limiting is skipped rather than failing requests — production deployments set
REDIS_URL for Celery anyway, so the limiter is live wherever it matters.
"""

import redis

from app.config import settings
from fastapi import HTTPException

_redis_client: redis.Redis | None = None
_warned_missing_redis = False


def _get_client() -> redis.Redis | None:
    global _redis_client, _warned_missing_redis
    if not settings.redis_url:
        if not _warned_missing_redis:
            print("[ratelimit] REDIS_URL not set — rate limiting disabled")
            _warned_missing_redis = True
        return None
    if _redis_client is None:
        _redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


def check_rate_limit(key: str, limit: int, window_seconds: int) -> None:
    """Raises HTTPException(429) if `key` has been hit more than `limit` times
    within the trailing `window_seconds`."""
    client = _get_client()
    if client is None:
        return

    redis_key = f"ratelimit:{key}"
    count = client.incr(redis_key)
    if count == 1:
        client.expire(redis_key, window_seconds)
    if count > limit:
        raise HTTPException(429, "Too many requests — please slow down.")
