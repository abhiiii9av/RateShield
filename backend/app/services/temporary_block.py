from app.core.redis import redis_client

VIOLATION_LIMIT = 3
VIOLATION_WINDOW_SEC = 600
BLOCK_DURATION_SEC = 900

def get_block_key(client_id: str, identifier: str) -> str:
    return f"blocked:{client_id}:{identifier}"

def get_violation_key(client_id:str, identifier: str) -> str:
    return f"violations:{client_id}:{identifier}"

def is_temporarily_blocked(client_id:str, identifier:str) -> tuple[bool,int]:
    key = get_block_key(client_id,identifier)
    exists  = redis_client.exists(key)

    if not exists:
        return False, 0

    ttl = redis_client.ttl(key)
    return True, max(ttl,0)

def record_violations(client_id:str, identifier:str) -> tuple[bool,int]:
    violation_key = get_violation_key(client_id,identifier)

    current_count = redis_client.incr(violation_key)

    if current_count == 1:
        redis_client.expire(violation_key, VIOLATION_WINDOW_SEC)

    if current_count >= VIOLATION_LIMIT:
        block_key = get_block_key(client_id,identifier)
        redis_client.set(block_key,"1",ex=BLOCK_DURATION_SEC)
        return True, BLOCK_DURATION_SEC

    return False,0
