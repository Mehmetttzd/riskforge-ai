from __future__ import annotations

from pydantic import BaseModel, Field


class TransactionIn(BaseModel):
    id: str = Field(..., min_length=8, max_length=64)
    customer_id: str = Field(..., min_length=3, max_length=64)
    amount: float = Field(..., ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=8)

    country: str | None = Field(default=None, min_length=2, max_length=2)
    ip_address: str | None = None
    device_id: str | None = None
    merchant: str | None = None


class TransactionDecisionOut(BaseModel):
    transaction_id: str
    score: int
    decision: str
    reason: str
