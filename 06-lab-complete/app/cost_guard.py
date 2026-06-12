"""Monthly budget protection stored in Redis."""
import hashlib
from datetime import datetime, timezone

from fastapi import HTTPException

from app.config import settings
from app.redis_client import get_redis


INPUT_COST_PER_1K = 0.00015
OUTPUT_COST_PER_1K = 0.0006


def _month_key(api_key: str) -> str:
    digest = hashlib.sha256(api_key.encode("utf-8")).hexdigest()
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    return f"cost:{digest}:{month}"


def estimate_cost(input_tokens: int = 0, output_tokens: int = 0) -> float:
    return (
        (input_tokens / 1000) * INPUT_COST_PER_1K
        + (output_tokens / 1000) * OUTPUT_COST_PER_1K
    )


def check_and_record_cost(api_key: str, input_tokens: int = 0, output_tokens: int = 0) -> float:
    redis_client = get_redis()
    key = _month_key(api_key)
    current = float(redis_client.get(key) or 0.0)
    cost = estimate_cost(input_tokens, output_tokens)
    if current + cost > settings.monthly_budget_usd:
        raise HTTPException(
            status_code=402,
            detail="Monthly budget exhausted. Try again next month.",
        )
    total = redis_client.incrbyfloat(key, cost)
    redis_client.expire(key, 60 * 60 * 24 * 45)
    return float(total)


def get_monthly_cost(api_key: str) -> float:
    return float(get_redis().get(_month_key(api_key)) or 0.0)
