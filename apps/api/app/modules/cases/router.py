from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.deps import get_db
from app.modules.cases.schemas import CaseOut, CaseAssignIn, CaseResolveIn
from app.modules.cases.service import (
    get_case,
    list_cases,
    assign_case,
    resolve_case,
)

router = APIRouter(prefix="/cases", tags=["cases"])


def to_out(c) -> CaseOut:
    return CaseOut(
        id=c.id,
        transaction_id=c.transaction_id,
        status=c.status,
        priority=c.priority,
        assigned_to=c.assigned_to,
        created_at=c.created_at.isoformat(),
        updated_at=c.updated_at.isoformat(),
        resolved_at=c.resolved_at.isoformat() if c.resolved_at else None,
        resolution_note=c.resolution_note,
    )


@router.get("", response_model=list[CaseOut])
async def get_cases(
    status: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
) -> list[CaseOut]:
    cases = await list_cases(db, status=status)
    return [to_out(c) for c in cases]


@router.get("/{case_id}", response_model=CaseOut)
async def get_case_detail(case_id: str, db: AsyncSession = Depends(get_db)) -> CaseOut:
    c = await get_case(db, case_id)
    if c is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return to_out(c)


@router.post("/{case_id}/assign", response_model=CaseOut)
async def assign(case_id: str, payload: CaseAssignIn, db: AsyncSession = Depends(get_db)) -> CaseOut:
    c = await get_case(db, case_id)
    if c is None:
        raise HTTPException(status_code=404, detail="Case not found")
    updated = await assign_case(db=db, case=c, assigned_to=payload.assigned_to, new_status=payload.status)
    return to_out(updated)


@router.post("/{case_id}/resolve", response_model=CaseOut)
async def resolve(case_id: str, payload: CaseResolveIn, db: AsyncSession = Depends(get_db)) -> CaseOut:
    c = await get_case(db, case_id)
    if c is None:
        raise HTTPException(status_code=404, detail="Case not found")
    updated = await resolve_case(db=db, case=c, resolution_note=payload.resolution_note)
    return to_out(updated)
