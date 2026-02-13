from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.case import Case
from app.db.models.audit_log import AuditLog


async def get_case(db: AsyncSession, case_id: str) -> Case | None:
    res = await db.execute(select(Case).where(Case.id == case_id))
    return res.scalar_one_or_none()


async def list_cases(db: AsyncSession, status: str | None = None) -> list[Case]:
    stmt = select(Case).order_by(desc(Case.created_at))
    if status:
        stmt = stmt.where(Case.status == status)
    res = await db.execute(stmt)
    return list(res.scalars().all())


async def get_case_by_transaction(db: AsyncSession, tx_id: str) -> Case | None:
    res = await db.execute(select(Case).where(Case.transaction_id == tx_id))
    return res.scalar_one_or_none()


async def create_case_for_transaction(
    *,
    db: AsyncSession,
    tx_id: str,
    priority: str,
) -> Case:
    now = datetime.utcnow()

    case = Case(
        id=str(uuid4()),
        transaction_id=tx_id,
        status="open",
        priority=priority,
        assigned_to=None,
        created_at=now,
        updated_at=now,
        resolved_at=None,
        resolution_note=None,
    )

    audit = AuditLog(
        id=str(uuid4()),
        entity_type="case",
        entity_id=case.id,
        action="created",
        details=f"tx_id={tx_id}; priority={priority}"[:500],
        created_at=now,
    )

    db.add(case)
    db.add(audit)
    await db.commit()
    return case


async def assign_case(
    *,
    db: AsyncSession,
    case: Case,
    assigned_to: str,
    new_status: str,
) -> Case:
    now = datetime.utcnow()

    case.assigned_to = assigned_to
    case.status = new_status
    case.updated_at = now

    audit = AuditLog(
        id=str(uuid4()),
        entity_type="case",
        entity_id=case.id,
        action="assigned",
        details=f"assigned_to={assigned_to}; status={new_status}"[:500],
        created_at=now,
    )

    db.add(audit)
    await db.commit()
    return case


async def resolve_case(
    *,
    db: AsyncSession,
    case: Case,
    resolution_note: str,
) -> Case:
    now = datetime.utcnow()

    case.status = "resolved"
    case.resolved_at = now
    case.updated_at = now
    case.resolution_note = resolution_note[:255]

    audit = AuditLog(
        id=str(uuid4()),
        entity_type="case",
        entity_id=case.id,
        action="resolved",
        details=f"note={resolution_note}"[:500],
        created_at=now,
    )

    db.add(audit)
    await db.commit()
    return case
