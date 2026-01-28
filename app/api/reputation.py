"""Reputation and trust score API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.reputation_engine import get_risk_level, should_throttle, should_block
from app.database import get_db
from app.schemas.reputation import ReputationEventResponse, ReputationSummary
from app.services.agent_service import get_agent
from app.services.reputation_service import get_reputation_history

router = APIRouter(prefix="/reputation", tags=["reputation"])


@router.get("/{agent_id}", response_model=ReputationSummary)
async def get_reputation(agent_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get an agent's reputation summary including trust score and recent events."""
    agent = await get_agent(db, agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    events = await get_reputation_history(db, agent_id)

    return ReputationSummary(
        agent_id=agent.id,
        trust_score=agent.trust_score,
        recent_events=[ReputationEventResponse.model_validate(e) for e in events],
    )


@router.get("/{agent_id}/risk")
async def get_risk_assessment(agent_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get a risk assessment for an agent based on trust score."""
    agent = await get_agent(db, agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    return {
        "agent_id": str(agent.id),
        "trust_score": agent.trust_score,
        "risk_level": get_risk_level(agent.trust_score),
        "throttled": should_throttle(agent.trust_score),
        "blocked": should_block(agent.trust_score),
    }
