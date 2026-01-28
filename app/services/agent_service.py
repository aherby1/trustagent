"""Service layer for agent identity management."""
from __future__ import annotations

import json
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.crypto import generate_keypair
from app.models.agent import Agent, AgentStatus


async def register_agent(db: AsyncSession, name: str, owner: str, description: Optional[str], capabilities: Optional[list[str]]) -> tuple[Agent, str]:
    """Register a new agent, generating its keypair.

    Returns:
        (agent, private_key_hex) - private key is only returned once.
    """
    private_key, public_key = generate_keypair()

    agent = Agent(
        name=name,
        owner=owner,
        description=description,
        public_key=public_key,
        capabilities=json.dumps(capabilities) if capabilities else None,
        status=AgentStatus.active,
        trust_score=settings.default_trust_score,
    )
    db.add(agent)
    await db.commit()
    await db.refresh(agent)
    return agent, private_key


async def get_agent(db: AsyncSession, agent_id: UUID) -> Optional[Agent]:
    """Retrieve an agent by ID."""
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    return result.scalar_one_or_none()


async def get_agents_by_owner(db: AsyncSession, owner: str) -> list[Agent]:
    """Retrieve all agents belonging to an owner."""
    result = await db.execute(select(Agent).where(Agent.owner == owner))
    return list(result.scalars().all())


async def update_agent_status(db: AsyncSession, agent_id: UUID, status: AgentStatus) -> Optional[Agent]:
    """Update an agent's status (active, suspended, revoked)."""
    agent = await get_agent(db, agent_id)
    if agent is None:
        return None
    agent.status = status
    await db.commit()
    await db.refresh(agent)
    return agent


async def update_trust_score(db: AsyncSession, agent_id: UUID, new_score: int) -> Optional[Agent]:
    """Update an agent's trust score."""
    agent = await get_agent(db, agent_id)
    if agent is None:
        return None
    agent.trust_score = max(settings.min_trust_score, min(settings.max_trust_score, new_score))
    await db.commit()
    await db.refresh(agent)
    return agent
