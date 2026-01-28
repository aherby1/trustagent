from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import String, Text, Integer, Boolean, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

import enum


class PolicyEffect(str, enum.Enum):
    allow = "allow"
    deny = "deny"


class Policy(Base):
    __tablename__ = "policies"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class PolicyRule(Base):
    __tablename__ = "policy_rules"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    policy_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("policies.id"), nullable=False)
    resource: Mapped[str] = mapped_column(String(255), nullable=False)  # e.g., "billing", "emails", "payments"
    action: Mapped[str] = mapped_column(String(255), nullable=False)  # e.g., "read", "write", "delete", "execute"
    effect: Mapped[PolicyEffect] = mapped_column(SAEnum(PolicyEffect), nullable=False)
    max_amount: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # spending limit in cents
    rate_limit: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # max requests per minute
    requires_approval: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
