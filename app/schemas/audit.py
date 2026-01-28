from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel

from app.models.audit import AuditDecision


class AuditLogResponse(BaseModel):
    id: UUID
    agent_id: UUID
    owner: str
    action: str
    resource: str
    decision: AuditDecision
    risk_score: int
    details: Optional[str]
    timestamp: datetime

    model_config = {"from_attributes": True}


class AuditQuery(BaseModel):
    agent_id: Optional[UUID] = None
    owner: Optional[str] = None
    decision: Optional[AuditDecision] = None
    limit: int = 50
    offset: int = 0
