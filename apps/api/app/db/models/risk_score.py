from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class RiskScore(Base):
    __tablename__ = "risk_scores"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    transaction_id: Mapped[str] = mapped_column(String(36), index=True)

    score: Mapped[int] = mapped_column(Integer)  # final score (0-100)
    decision: Mapped[str] = mapped_column(String(16))  # approve/review/block
    reason: Mapped[str] = mapped_column(String(255))

    # NEW (ML-ready fields)
    rule_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ml_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(64), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
    )
