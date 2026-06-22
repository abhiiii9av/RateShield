from datetime import datetime

from pydantic import BaseModel

from app.models.rate_limit_rule import IdentifierType, RateLimitAlgorithm

class RateLimitRuleCreate(BaseModel):
    api_key: str
    endpoint: str
    limit: int
    window_sec: int
    identifier_type: IdentifierType
    algorithm: RateLimitAlgorithm



class RateLimitRuleResponse(BaseModel):
    id:str
    endpoint: str
    limit: int
    window_sec: int
    identifier_type: IdentifierType
    algorithm: RateLimitAlgorithm
    created_at: datetime
    api_client_id: str

    model_config = {"from_attributes":True}
    
