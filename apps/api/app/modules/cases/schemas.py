from __future__ import annotations

from pydantic import BaseModel, Field


class CaseOut(BaseModel):
    id: str
    transaction_id: str
    status: str
    priority: str
    assigned_to: str | None = None
    created_at: str
    updated_at: str
    resolved_at: str | None = None
    resolution_note: str | None = None


class CaseAssignIn(BaseModel):
    assigned_to: str = Field(..., min_length=2, max_length=64)
    status: str = Field(default="investigating")  # optional, but defaults to investigating


class CaseResolveIn(BaseModel):
    resolution_note: str = Field(..., min_length=3, max_length=255)
