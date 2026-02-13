from __future__ import annotations

from datetime import datetime
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(32))   # "transaction"
    entity_id: Mapped[str] = mapped_column(String(64))     # transaction_id
    action: Mapped[str] = mapped_column(String(32))        # "scored"
    details: Mapped[str] = mapped_column(String(500))      # short JSON-ish text

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
