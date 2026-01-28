from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel

from app.models.policy import PolicyEffect


class PolicyRuleCreate(BaseModel):
    resource: str
    action: str
    effect: PolicyEffect
    max_amount: Optional[int] = None
    rate_limit: Optional[int] = None
    requires_approval: bool = False


class PolicyRuleResponse(BaseModel):
    id: UUID
    policy_id: UUID
    resource: str
    action: str
    effect: PolicyEffect
    max_amount: Optional[int]
    rate_limit: Optional[int]
    requires_approval: bool

    model_config = {"from_attributes": True}


class PolicyCreate(BaseModel):
    agent_id: UUID
    name: str
    description: Optional[str] = None
    rules: list[PolicyRuleCreate]


class PolicyResponse(BaseModel):
    id: UUID
    agent_id: UUID
    name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime
    rules: list[PolicyRuleResponse] = []

    model_config = {"from_attributes": True}


class PolicyCheckRequest(BaseModel):
    agent_id: UUID
    resource: str
    action: str
    amount: Optional[int] = None


class PolicyCheckResponse(BaseModel):
    allowed: bool
    reason: str
    requires_approval: bool = False
    matched_rule_id: Optional[UUID] = None
