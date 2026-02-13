from __future__ import annotations

from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.deps import get_db
from app.db.models.transaction import Transaction
from app.db.models.transaction_label import TransactionLabel

router = APIRouter(prefix="/ml", tags=["ml"])


class LabelIn(BaseModel):
    transaction_id: str = Field(..., min_length=4, max_length=64)
    label: int = Field(..., ge=0, le=1)
    source: str = Field(default="manual", min_length=3, max_length=32)


@router.post("/labels")
async def label_transaction(payload: LabelIn, db: AsyncSession = Depends(get_db)) -> dict:
    tx = (await db.execute(select(Transaction).where(Transaction.id == payload.transaction_id))).scalar_one_or_none()
    if tx is None:
        raise HTTPException(status_code=404, detail="Transaction not found")

    lab = TransactionLabel(
        id=str(uuid4()),
        transaction_id=payload.transaction_id,
        label=int(payload.label),
        source=payload.source,
    )
    db.add(lab)
    await db.commit()
    return {"ok": True, "transaction_id": payload.transaction_id, "label": payload.label, "source": payload.source}
