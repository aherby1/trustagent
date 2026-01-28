"""Signed request authentication API endpoints."""
from __future__ import annotations

from datetime import datetime, timezone, timedelta
from typing import Set

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.crypto import verify_signature
from app.core.reputation_engine import should_block
from app.database import get_db
from app.models.agent import AgentStatus
from app.schemas.auth import SignedRequest, AuthVerifyResponse
from app.services.agent_service import get_agent
from app.services.reputation_service import record_event

router = APIRouter(prefix="/auth", tags=["auth"])

# In-memory nonce store (use Redis in production)
_used_nonces: Set[str] = set()


@router.post("/verify", response_model=AuthVerifyResponse)
async def verify_signed_request(payload: SignedRequest, db: AsyncSession = Depends(get_db)):
    """Verify a signed agent request.

    Checks:
    1. Agent exists and is active
    2. Agent is not blocked by trust score
    3. Timestamp is within acceptable window
    4. Nonce has not been used (replay protection)
    5. Signature is valid
    """
    # 1. Agent exists
    agent = await get_agent(db, payload.agent_id)
    if agent is None:
        return AuthVerifyResponse(valid=False, reason="Agent not found")

    # 2. Agent is active
    if agent.status != AgentStatus.active:
        return AuthVerifyResponse(valid=False, agent_id=agent.id, reason=f"Agent is {agent.status.value}")

    # 3. Trust score check
    if should_block(agent.trust_score):
        return AuthVerifyResponse(valid=False, agent_id=agent.id, reason="Agent blocked due to low trust score")

    # 4. Timestamp freshness
    try:
        request_time = datetime.fromisoformat(payload.timestamp)
    except ValueError:
        await record_event(db, agent.id, "auth_failure", "Invalid timestamp format")
        return AuthVerifyResponse(valid=False, agent_id=agent.id, reason="Invalid timestamp format")

    now = datetime.now(timezone.utc)
    if request_time.tzinfo is None:
        request_time = request_time.replace(tzinfo=timezone.utc)

    delta = abs((now - request_time).total_seconds())
    if delta > settings.nonce_expiry_seconds:
        await record_event(db, agent.id, "auth_failure", "Request timestamp too old")
        return AuthVerifyResponse(valid=False, agent_id=agent.id, reason="Request expired")

    # 5. Replay protection
    nonce_key = f"{payload.agent_id}:{payload.nonce}"
    if nonce_key in _used_nonces:
        await record_event(db, agent.id, "replay_attack", "Duplicate nonce detected")
        return AuthVerifyResponse(valid=False, agent_id=agent.id, reason="Nonce already used (replay detected)")

    # 6. Signature verification
    message = f"{payload.timestamp}:{payload.nonce}:{payload.body}"
    valid = verify_signature(message, payload.signature, agent.public_key)

    if not valid:
        await record_event(db, agent.id, "auth_failure", "Invalid signature")
        return AuthVerifyResponse(valid=False, agent_id=agent.id, reason="Invalid signature")

    # Success
    _used_nonces.add(nonce_key)
    await record_event(db, agent.id, "auth_success", "Signed request verified")
    return AuthVerifyResponse(valid=True, agent_id=agent.id, reason="Authenticated")
