from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.audit_log import AuditLog
from app.db.models.risk_score import RiskScore
from app.db.models.transaction import Transaction


async def persist_transaction_bundle(
    *,
    db: AsyncSession,
    tx_id: str,
    customer_id: str,
    amount: float,
    currency: str,
    country: str | None,
    ip_address: str | None,
    device_id: str | None,
    merchant: str | None,
    rule_score: int,
    ml_score: int | None,
    model_version: str | None,
    final_score: int,
    decision: str,
    reason: str,
) -> None:
    now = datetime.now(timezone.utc)

    tx = Transaction(
        id=tx_id,
        customer_id=customer_id,
        amount=amount,
        currency=currency,
        country=country,
        ip_address=ip_address,
        device_id=device_id,
        merchant=merchant,
        created_at=now,
    )

    rs = RiskScore(
        id=str(uuid4()),
        transaction_id=tx_id,
        score=final_score,
        decision=decision,
        reason=reason[:255],
        rule_score=rule_score,
        ml_score=ml_score,
        model_version=model_version,
        created_at=now,
    )

    audit = AuditLog(
        id=str(uuid4()),
        entity_type="transaction",
        entity_id=tx_id,
        action="scored",
        details=f"score={final_score}; decision={decision}; reason={reason}"[:500],
        created_at=now,
    )

    db.add(tx)
    db.add(rs)
    db.add(audit)

    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise


async def log_idempotent_replay(
    db: AsyncSession,
    tx_id: str,
) -> None:
    now = datetime.now(timezone.utc)

    audit = AuditLog(
        id=str(uuid4()),
        entity_type="transaction",
        entity_id=tx_id,
        action="idempotent_replay",
        details="transaction already exists; returning latest decision"[:500],
        created_at=now,
    )

    db.add(audit)

    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise
