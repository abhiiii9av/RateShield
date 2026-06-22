from app.core.redis import redis_client

ABUSE_SCORE_TTL_SEC = 3600
HIGH_RISK_THRESHOLD = 71
MAX_ABUSE_SCORE = 100
MIN_ABUSE_SCORE = 0


def get_abuse_score_key(client_id:str, identifier: str) -> str:
    return f"abuse_score:{client_id}:{identifier}"

def clamp_score(score:int) -> int:
    return max(MIN_ABUSE_SCORE,min(MAX_ABUSE_SCORE,score))

def get_risk_level(score:int) -> str:
    if score >= 71:
        return "high"
    if score >= 31:
        return "medium"

    return "low"

def update_abuse_score(client_id:str, identifier:str , delta: int) -> tuple[int,str]:
    key = get_abuse_score_key(client_id,identifier)

    current_value = redis_client.get(key)
    current_score = int(current_value) if current_value is not None else 0

    new_score = clamp_score(current_score + delta)

    redis_client.set(key,new_score, ex = ABUSE_SCORE_TTL_SEC)
    return new_score, get_risk_level(new_score)


def should_block_for_abuse(score:int) -> bool:
    return score >= HIGH_RISK_THRESHOLD