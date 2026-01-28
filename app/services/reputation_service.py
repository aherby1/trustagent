"""Service layer for reputation management."""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.reputation_engine import (
    REPUTATION_EVENTS,
    calculate_new_score,
)
from app.models.agent import Agent
from app.models.reputation import ReputationEvent
from app.services.agent_service import get_agent, update_trust_score


async def record_event(
    db: AsyncSession,
    agent_id: UUID,
    event_type: str,
    reason: Optional[str] = None,
) -> Optional[ReputationEvent]:
    """Record a reputation event and update the agent's trust score.

    Returns None if the agent doesn't exist or event type is unknown.
    """
    event_config = REPUTATION_EVENTS.get(event_type)
    if event_config is None:
        return None

    agent = await get_agent(db, agent_id)
    if agent is None:
        return None

    delta = event_config["delta"]
    new_score = calculate_new_score(agent.trust_score, delta)

    event = ReputationEvent(
        agent_id=agent_id,
        event_type=event_type,
        score_delta=delta,
        reason=reason or event_config["description"],
    )
    db.add(event)

    await update_trust_score(db, agent_id, new_score)

    await db.commit()
    await db.refresh(event)
    return event


async def get_reputation_history(
    db: AsyncSession,
    agent_id: UUID,
    limit: int = 20,
) -> list[ReputationEvent]:
    """Get recent reputation events for an agent."""
    result = await db.execute(
        select(ReputationEvent)
        .where(ReputationEvent.agent_id == agent_id)
        .order_by(ReputationEvent.timestamp.desc())
        .limit(limit)
    )
    return list(result.scalars().all())
