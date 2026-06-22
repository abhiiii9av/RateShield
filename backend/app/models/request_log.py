from datetime import datetime
from enum import Enum
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Enum as SqlEnum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

class RequestDecisionReason(str, Enum):
    allowed = "allowed"
    rate_limit_exceeded = "rate_limit_exceeded"
    temporary_block = "temporary_block"
    high_abuse_score = "high_abuse_score"


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"

class RequestLog(Base):
    __tablename__ = "request_logs"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    identifier: Mapped[str] = mapped_column(String(255), nullable=False)
    endpoint: Mapped[str] = mapped_column(String(255), nullable=False)
    allowed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    reason: Mapped[RequestDecisionReason] = mapped_column(
        SqlEnum(RequestDecisionReason),
        nullable=False,
    )
    remaining: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(500), nullable=True)
    abuse_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    risk_level: Mapped[RiskLevel | None] = mapped_column(
        SqlEnum(RiskLevel),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    api_client_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("api_clients.id"),
        nullable=False,
    )
    api_client = relationship("ApiClient", back_populates="logs")