from pydantic import BaseModel

class RateLimitCheckRequest(BaseModel):
    api_key: str
    identifier: str
    endpoint: str


class RateLimitCheckResponse(BaseModel):
    allowed: bool
    limit: int
    remaining: int
    retry_after: int
    reason: str
    abuse_score: int
    risk_level: str





