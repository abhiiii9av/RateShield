from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.models.api_client import ApiClient
from app.models.rate_limit_rule import RateLimitRule
from app.schemas.rate_limit_rule import RateLimitRuleCreate, RateLimitRuleResponse

router = APIRouter(prefix="/rules", tags=["rules"])

@router.post("",response_model=RateLimitRuleResponse, status_code=status.HTTP_201_CREATED)
def create_rule(payload: RateLimitRuleCreate, db:Session = Depends(get_db)):
    client = db.query(ApiClient).filter(ApiClient.api_key == payload.api_key).first()

    if client is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail="API client not found",
        )

    rule = RateLimitRule(
        endpoint=payload.endpoint,
        limit=payload.limit,
        window_sec=payload.window_sec,
        identifier_type=payload.identifier_type,
        algorithm=payload.algorithm,
        api_client_id=client.id,
    )

    db.add(rule)
    db.commit()
    db.refresh(rule)

    return rule