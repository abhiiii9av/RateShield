import time
import uuid
from app.core.redis import redis_client

def sliding_window_check(identifier: str, endpoint: str, limit:int, window_sec: int) -> dict:
    key = f"rate_limit:sliding:{identifier}:{endpoint}"

    now = time.time()
    window_start = now - window_sec

    redis_client.zremrangebyscore(key,0,window_start)

    current_count = redis_client.zcard(key)

    allowed = current_count < limit

    if allowed:
        member = f"{now}:{uuid.uuid4()}"
        redis_client.zadd(key, {member: now})
        redis_client.expire(key,window_sec)
        current_count+=1

    remaining = max(0, limit- current_count)

    oldest_entries = redis_client.zrange(key,0,0,withscores=True)

    if oldest_entries:
        oldest_score = oldest_entries[0][1]
        retry_after = max(0,int(window_sec - (now - oldest_score)))
    else:
        retry_after = window_sec


    return{
        "allowed":allowed,
        "limit":limit,
        "remaining":remaining,
        "retry_after":retry_after,
    }
