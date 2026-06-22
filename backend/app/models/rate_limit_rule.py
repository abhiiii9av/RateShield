from datetime import datetime
from enum import Enum
from uuid import uuid4

from sqlalchemy import DateTime,Enum as SqlEnum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

class IdentifierType(str,Enum):
    ip = "ip"
    user = "user"
    api_key = "api_key"
    phone = "phone"

class RateLimitAlgorithm(str,Enum):
    fixed_window = "fixed_window"
    sliding_window = "sliding_window"
    token_bucket = "token_bucket"

class RateLimitRule(Base):
    __tablename__ = "rate_limit_rules"
    __table_args__ = (
        UniqueConstraint("api_client_id","endpoint","identifier_type",name = "uq_rule_scope"),
    )

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default = lambda: str(uuid4()),
    )
    endpoint: Mapped[str] = mapped_column(String(255), nullable = False)
    limit: Mapped[int] = mapped_column(Integer, nullable = False)
    window_sec: Mapped[int] = mapped_column(Integer, nullable = False)
    identifier_type: Mapped[IdentifierType] = mapped_column(
        SqlEnum(IdentifierType),
        nullable=False,
    )
    algorithm: Mapped[RateLimitAlgorithm] = mapped_column(
        SqlEnum(RateLimitAlgorithm),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default = datetime.utcnow,
        nullable=False,
    )

    api_client_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("api_clients.id"),
        nullable=False,
    )

    api_client = relationship("ApiClient",back_populates="rules")