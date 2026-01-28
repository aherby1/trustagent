"""Service layer for audit logging."""
from __future__ import annotations

import json
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditLog, AuditDecision


async def log_action(
    db: AsyncSession,
    agent_id: UUID,
    owner: str,
    action: str,
    resource: str,
    decision: AuditDecision,
    risk_score: int = 0,
    details: Optional[dict] = None,
) -> AuditLog:
    """Create an audit log entry."""
    entry = AuditLog(
        agent_id=agent_id,
        owner=owner,
        action=action,
        resource=resource,
        decision=decision,
        risk_score=risk_score,
        details=json.dumps(details) if details else None,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return entry


async def query_logs(
    db: AsyncSession,
    agent_id: Optional[UUID] = None,
    owner: Optional[str] = None,
    decision: Optional[AuditDecision] = None,
    limit: int = 50,
    offset: int = 0,
) -> list[AuditLog]:
    """Query audit logs with optional filters."""
    query = select(AuditLog).order_by(AuditLog.timestamp.desc())

    if agent_id is not None:
        query = query.where(AuditLog.agent_id == agent_id)
    if owner is not None:
        query = query.where(AuditLog.owner == owner)
    if decision is not None:
        query = query.where(AuditLog.decision == decision)

    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())
