"""Redis-backed fixed-window rate limiter."""
import hashlib

from fastapi import HTTPException

from app.config import settings
from app.redis_client import get_redis


def _bucket_for(api_key: str) -> str:
    digest = hashlib.sha256(api_key.encode("utf-8")).hexdigest()
    return f"rate:{digest}"


def check_rate_limit(api_key: str) -> None:
    key = _bucket_for(api_key)
    redis_client = get_redis()
    count = redis_client.incr(key)
    if count == 1:
        redis_client.expire(key, 60)
    if count > settings.rate_limit_per_minute:
        ttl = max(redis_client.ttl(key), 1)
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded: {settings.rate_limit_per_minute} req/min",
            headers={"Retry-After": str(ttl)},
        )
