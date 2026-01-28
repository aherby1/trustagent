"""Agent identity (passport) API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.agent import AgentCreate, AgentResponse, AgentRegistered, AgentStatusUpdate
from app.services.agent_service import register_agent, get_agent, get_agents_by_owner, update_agent_status

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/", response_model=AgentRegistered, status_code=201)
async def create_agent(payload: AgentCreate, db: AsyncSession = Depends(get_db)):
    """Register a new agent and return its passport with private key (one-time)."""
    agent, private_key = await register_agent(
        db,
        name=payload.name,
        owner=payload.owner,
        description=payload.description,
        capabilities=payload.capabilities,
    )
    return AgentRegistered(
        agent=AgentResponse.model_validate(agent),
        private_key=private_key,
    )


@router.get("/{agent_id}", response_model=AgentResponse)
async def read_agent(agent_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get an agent's passport by ID."""
    agent = await get_agent(db, agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    return AgentResponse.model_validate(agent)


@router.get("/owner/{owner}", response_model=list[AgentResponse])
async def list_agents_by_owner(owner: str, db: AsyncSession = Depends(get_db)):
    """List all agents belonging to an owner."""
    agents = await get_agents_by_owner(db, owner)
    return [AgentResponse.model_validate(a) for a in agents]


@router.patch("/{agent_id}/status", response_model=AgentResponse)
async def change_agent_status(agent_id: UUID, payload: AgentStatusUpdate, db: AsyncSession = Depends(get_db)):
    """Update an agent's status (active, suspended, revoked)."""
    agent = await update_agent_status(db, agent_id, payload.status)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    return AgentResponse.model_validate(agent)
