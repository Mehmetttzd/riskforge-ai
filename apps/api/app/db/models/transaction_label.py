from __future__ import annotations

from datetime import datetime
from sqlalchemy import String, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class TransactionLabel(Base):
    __tablename__ = "transaction_labels"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    transaction_id: Mapped[str] = mapped_column(String(36), index=True)
    label: Mapped[int] = mapped_column(Integer)  # 0/1
    source: Mapped[str] = mapped_column(String(32), default="manual")  # manual/chargeback/synthetic

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
