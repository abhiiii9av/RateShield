from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.models.api_client import ApiClient
from app.models.rate_limit_rule import RateLimitAlgorithm, RateLimitRule
from app.models.request_log import RequestDecisionReason, RequestLog
from app.schemas.check import RateLimitCheckRequest, RateLimitCheckResponse
from app.services.fixed_window import fixed_window_check
from app.services.sliding_window import sliding_window_check
from app.services.token_bucket import token_bucket_check
from app.services.temporary_block import is_temporarily_blocked,record_violations
from app.services.abuse_score import (
    get_risk_level,
    should_block_for_abuse,
    update_abuse_score,
)



router = APIRouter(prefix="/check", tags=["check"])

@router.post("", response_model = RateLimitCheckResponse)
def check_rate_limit(
    payload: RateLimitCheckRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    client = db.query(ApiClient).filter(ApiClient.api_key == payload.api_key).first()
    if client is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    blocked,block_ttl = is_temporarily_blocked(client.id,payload.identifier)
    if blocked:
        abuse_score, risk_level = update_abuse_score(client.id,payload.identifier,30)
        result = {
            "allowed": False,
            "limit": 0,
            "remaining": 0,
            "retry_after": block_ttl,
            "reason": "temporary_block",
            "abuse_score": abuse_score,
            "risk_level":risk_level,
        }

        log = RequestLog(
            identifier=payload.identifier,
            endpoint=payload.endpoint,
            allowed=False,
            reason = RequestDecisionReason.temporary_block,
            remaining=0,
            abuse_score = abuse_score,
            risk_level = risk_level,
            api_client_id=client.id,
        )
        db.add(log)
        db.commit()

        response.status_code = status.HTTP_429_TOO_MANY_REQUESTS
        return result

    rule = (
        db.query(RateLimitRule)
        .filter(
            RateLimitRule.api_client_id == client.id,
            RateLimitRule.endpoint == payload.endpoint,
        )
        .first()
    )

    if rule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No rule found for this endpoint",
        )

    # if rule.algorithm != RateLimitAlgorithm.fixed_window:
    #     raise HTTPException(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         detail="This v1 check endpoint currently supports only fixed_window",
    #     )

    if rule.algorithm == RateLimitAlgorithm.fixed_window:
        result = fixed_window_check(
            identifier=payload.identifier,
            endpoint=payload.endpoint,
            limit=rule.limit,
            window_sec=rule.window_sec,
    )
    elif rule.algorithm == RateLimitAlgorithm.sliding_window:
        result = sliding_window_check(
            identifier=payload.identifier,
            endpoint=payload.endpoint,
            limit=rule.limit,
            window_sec=rule.window_sec,
        )
    elif rule.algorithm == RateLimitAlgorithm.token_bucket:
        result = token_bucket_check(
            identifier=payload.identifier,
            endpoint=payload.endpoint,
            limit=rule.limit,
            window_sec=rule.window_sec,
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This endpoint does not support the configured algorithm yet",
        )
    result["reason"] = "allowed" if result["allowed"] else "rate_limit_exceeded"
    if result["reason"] == "allowed":
        score_delta = -1
    else:
        score_delta = 20

    abuse_score, risk_level = update_abuse_score(client.id,payload.identifier, score_delta)

    result["abuse_score"] = abuse_score
    result["risk_level"] = risk_level
    if should_block_for_abuse(abuse_score) and result["allowed"]:
        result["allowed"] = False
        result["reason"] = "high_abuse_score"
        result["remaining"] = 0
        result["retry_after"] = max(result["retry_after"], 60)


    if result["reason"] == "rate_limit_exceeded":
        newly_blocked, block_ttl = record_violations(client.id,payload.identifier)
        if newly_blocked:
            result["reason"] = "temporary_block"
            result["retry_after"] = block_ttl

    

    log = RequestLog(
        identifier = payload.identifier,
        endpoint = payload.endpoint,
        allowed=result["allowed"],
        reason=(
            RequestDecisionReason.allowed
            if result["reason"] == "allowed"
            else RequestDecisionReason.temporary_block
            if result["reason"] == "temporary_block"
            else RequestDecisionReason.high_abuse_score
            if result["reason"] == "high_abuse_score"
            else RequestDecisionReason.rate_limit_exceeded
        ),
        remaining=result["remaining"],
        abuse_score=abuse_score,
        risk_level=risk_level,
        api_client_id=client.id,
        
    )
    db.add(log)
    db.commit()

    if not result["allowed"]:
        response.status_code = status.HTTP_429_TOO_MANY_REQUESTS

    return result





















