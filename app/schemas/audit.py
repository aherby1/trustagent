from datetime import datetime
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
    details: str | None
    timestamp: datetime

    model_config = {"from_attributes": True}


class AuditQuery(BaseModel):
    agent_id: UUID | None = None
    owner: str | None = None
    decision: AuditDecision | None = None
    limit: int = 50
    offset: int = 0
