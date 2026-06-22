import time

from app.core.redis import redis_client

def token_bucket_check(identifier: str, endpoint: str, limit: int, window_sec:int) -> dict:
    key = f"rate_limit:token:{identifier}:{endpoint}"

    now = time.time()
    refill_rate = limit/window_sec

    data = redis_client.hgetall(key)

    if data:
        tokens = float(data.get("tokens",limit))
        last_refill = float(data.get("last_refill",now))
    else:
        tokens = float(limit)
        last_refill = now

    elapsed = now - last_refill
    tokens = min(float(limit),tokens + elapsed*refill_rate)

    allowed = tokens >= 1.0

    if allowed:
        tokens -= 1.0

    redis_client.hset(
        key,
        mapping={
            "tokens":tokens,
            "last_refill":now,
        },
    )

    redis_client.expire(key, window_sec)
    remaining = max(0,int(tokens))

    if allowed:
        retry_after = 0
    else:
        needed = 1.0 - tokens
        retry_after = max(1,int(needed/refill_rate))

    return {
        "allowed":allowed,
        "limit":limit,
        "remaining":remaining,
        "retry_after":retry_after,
    }

