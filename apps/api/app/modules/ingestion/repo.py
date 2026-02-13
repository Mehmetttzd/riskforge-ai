from __future__ import annotations

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.transaction import Transaction
from app.db.models.risk_score import RiskScore


async def get_transaction(db: AsyncSession, tx_id: str) -> Transaction | None:
    res = await db.execute(select(Transaction).where(Transaction.id == tx_id))
    return res.scalar_one_or_none()


async def get_latest_risk_score(db: AsyncSession, tx_id: str) -> RiskScore | None:
    res = await db.execute(
        select(RiskScore)
        .where(RiskScore.transaction_id == tx_id)
        .order_by(desc(RiskScore.created_at))
        .limit(1)
    )
    return res.scalar_one_or_none()
