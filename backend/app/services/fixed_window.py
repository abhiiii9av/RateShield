from app.core.redis import redis_client

def fixed_window_check(identifier: str, endpoint: str, limit: int, window_sec: int) -> dict:
    key = f"rate_limit:{identifier}:{endpoint}"

    current_count = redis_client.incr(key)

    if current_count == 1:
        redis_client.expire(key,window_sec)

    ttl = redis_client.ttl(key)
    allowed = current_count <=limit
    remaining = max(0,limit - current_count)

    return{
        "allowed":allowed,
        "limit":limit,
        "remaining": remaining,
        "retry_after":max(ttl,0),
    }