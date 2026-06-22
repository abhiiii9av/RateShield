from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AnalyticsSummaryResponse(BaseModel):
    total_requests: int
    allowed_requests: int
    blocked_requests: int
    block_rate: float
    average_abuse_score: float

class RecentBlockItem(BaseModel):
    identifier: str
    endpoint: str
    reason: str
    abuse_score: Optional[int]
    risk_level: Optional[str]
    created_at: datetime

class TopEndpointItem(BaseModel):
    endpoint: str
    total_requests: int
    blocked_requests: int
    block_rate: float

class TopBlockedIdentifierItem(BaseModel):
    identifier: str
    blocked_count: int
    max_abuse_score: Optional[int]
    last_seen: datetime


