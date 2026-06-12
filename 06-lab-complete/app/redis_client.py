"""Redis connection helper used for stateless app data."""
import redis

from app.config import settings


def get_redis() -> redis.Redis:
    if not settings.redis_url:
        raise RuntimeError("REDIS_URL is not configured")
    return redis.from_url(settings.redis_url, decode_responses=True)
