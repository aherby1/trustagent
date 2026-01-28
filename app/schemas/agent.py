from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel

from app.models.agent import AgentStatus


class AgentCreate(BaseModel):
    name: str
    owner: str
    description: Optional[str] = None
    capabilities: Optional[list[str]] = None


class AgentResponse(BaseModel):
    id: UUID
    name: str
    owner: str
    description: Optional[str]
    public_key: str
    capabilities: Optional[str]
    status: AgentStatus
    trust_score: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AgentRegistered(BaseModel):
    agent: AgentResponse
    private_key: str  # Only returned once at registration


class AgentStatusUpdate(BaseModel):
    status: AgentStatus
