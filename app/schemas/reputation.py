from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ReputationEventResponse(BaseModel):
    id: UUID
    agent_id: UUID
    event_type: str
    score_delta: int
    reason: str
    timestamp: datetime

    model_config = {"from_attributes": True}


class ReputationSummary(BaseModel):
    agent_id: UUID
    trust_score: int
    recent_events: list[ReputationEventResponse]
