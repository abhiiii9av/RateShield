from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.models.request_log import RequestLog
from app.schemas.analytics import (
    AnalyticsSummaryResponse,
    RecentBlockItem,
    TopBlockedIdentifierItem,
    TopEndpointItem,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


def build_analytics_summary(db: Session) -> AnalyticsSummaryResponse:
    total_requests = db.query(func.count(RequestLog.id)).scalar() or 0

    allowed_requests = (
        db.query(func.count(RequestLog.id))
        .filter(RequestLog.allowed.is_(True))
        .scalar()
        or 0
    )

    blocked_requests = (
        db.query(func.count(RequestLog.id))
        .filter(RequestLog.allowed.is_(False))
        .scalar()
        or 0
    )

    average_abuse_score = db.query(func.avg(RequestLog.abuse_score)).scalar()
    average_abuse_score = round(float(average_abuse_score or 0), 2)
    block_rate = round((blocked_requests / total_requests) * 100, 2) if total_requests else 0.0

    return AnalyticsSummaryResponse(
        total_requests=total_requests,
        allowed_requests=allowed_requests,
        blocked_requests=blocked_requests,
        block_rate=block_rate,
        average_abuse_score=average_abuse_score,
    )


def build_recent_blocks(db: Session, limit: int = 20) -> list[RecentBlockItem]:
    logs = (
        db.query(RequestLog)
        .filter(RequestLog.allowed.is_(False))
        .order_by(RequestLog.created_at.desc())
        .limit(limit)
        .all()
    )

    return [
        RecentBlockItem(
            identifier=log.identifier,
            endpoint=log.endpoint,
            reason=log.reason.value if hasattr(log.reason, "value") else str(log.reason),
            abuse_score=log.abuse_score,
            risk_level=log.risk_level.value if log.risk_level else None,
            created_at=log.created_at,
        )
        for log in logs
    ]


def build_top_endpoints(db: Session) -> list[TopEndpointItem]:
    rows = (
        db.query(
            RequestLog.endpoint,
            func.count(RequestLog.id).label("total_requests"),
            func.sum(
                case(
                    (RequestLog.allowed.is_(False), 1),
                    else_=0,
                )
            ).label("blocked_requests"),
        )
        .group_by(RequestLog.endpoint)
        .order_by(func.count(RequestLog.id).desc())
        .all()
    )

    results = []
    for row in rows:
        total_requests = row.total_requests or 0
        blocked_requests = row.blocked_requests or 0
        block_rate = round((blocked_requests / total_requests) * 100, 2) if total_requests else 0.0

        results.append(
            TopEndpointItem(
                endpoint=row.endpoint,
                total_requests=total_requests,
                blocked_requests=blocked_requests,
                block_rate=block_rate,
            )
        )

    return results


def build_top_blocked_identifiers(db: Session) -> list[TopBlockedIdentifierItem]:
    rows = (
        db.query(
            RequestLog.identifier,
            func.count(RequestLog.id).label("blocked_count"),
            func.max(RequestLog.abuse_score).label("max_abuse_score"),
            func.max(RequestLog.created_at).label("last_seen"),
        )
        .filter(RequestLog.allowed.is_(False))
        .group_by(RequestLog.identifier)
        .order_by(func.count(RequestLog.id).desc())
        .all()
    )

    return [
        TopBlockedIdentifierItem(
            identifier=row.identifier,
            blocked_count=row.blocked_count or 0,
            max_abuse_score=row.max_abuse_score,
            last_seen=row.last_seen,
        )
        for row in rows
    ]


@router.get("/summary", response_model=AnalyticsSummaryResponse)
def get_analytics_summary(db: Session = Depends(get_db)):
    return build_analytics_summary(db)


@router.get("/recent-blocks", response_model=List[RecentBlockItem])
def get_recent_blocks(db: Session = Depends(get_db)):
    return build_recent_blocks(db)


@router.get("/top-endpoints", response_model=list[TopEndpointItem])
def get_top_endpoints(db: Session = Depends(get_db)):
    return build_top_endpoints(db)


@router.get("/top-blocked-identifiers", response_model=list[TopBlockedIdentifierItem])
def get_top_blocked_identifiers(db: Session = Depends(get_db)):
    return build_top_blocked_identifiers(db)


@router.get("/dashboard-data")
def get_dashboard_data(db: Session = Depends(get_db)):
    return {
        "summary": build_analytics_summary(db).model_dump(),
        "recent_blocks": [item.model_dump() for item in build_recent_blocks(db, limit=10)],
        "top_endpoints": [item.model_dump() for item in build_top_endpoints(db)],
        "top_blocked_identifiers": [item.model_dump() for item in build_top_blocked_identifiers(db)],
    }
