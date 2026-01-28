"""Audit log API endpoints."""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.audit import AuditDecision
from app.schemas.audit import AuditLogResponse
from app.services.audit_service import query_logs

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/", response_model=list[AuditLogResponse])
async def list_audit_logs(
    agent_id: Optional[UUID] = Query(None),
    owner: Optional[str] = Query(None),
    decision: Optional[AuditDecision] = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """Query audit logs with optional filters."""
    logs = await query_logs(
        db,
        agent_id=agent_id,
        owner=owner,
        decision=decision,
        limit=limit,
        offset=offset,
    )
    return [AuditLogResponse.model_validate(log) for log in logs]
