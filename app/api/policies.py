"""Policy management and evaluation API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.core.policy_engine import evaluate_policy
from app.models.audit import AuditDecision
from app.models.policy import Policy, PolicyRule
from app.schemas.policy import (
    PolicyCreate,
    PolicyResponse,
    PolicyRuleResponse,
    PolicyCheckRequest,
    PolicyCheckResponse,
)
from app.services.agent_service import get_agent
from app.services.audit_service import log_action
from app.services.reputation_service import record_event

router = APIRouter(prefix="/policies", tags=["policies"])


@router.post("/", response_model=PolicyResponse, status_code=201)
async def create_policy(payload: PolicyCreate, db: AsyncSession = Depends(get_db)):
    """Create a new policy with rules for an agent."""
    agent = await get_agent(db, payload.agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    policy = Policy(
        agent_id=payload.agent_id,
        name=payload.name,
        description=payload.description,
    )
    db.add(policy)
    await db.flush()

    rules = []
    for rule_data in payload.rules:
        rule = PolicyRule(
            policy_id=policy.id,
            resource=rule_data.resource,
            action=rule_data.action,
            effect=rule_data.effect,
            max_amount=rule_data.max_amount,
            rate_limit=rule_data.rate_limit,
            requires_approval=rule_data.requires_approval,
        )
        db.add(rule)
        rules.append(rule)

    await db.commit()
    await db.refresh(policy)
    for r in rules:
        await db.refresh(r)

    return PolicyResponse(
        id=policy.id,
        agent_id=policy.agent_id,
        name=policy.name,
        description=policy.description,
        is_active=policy.is_active,
        created_at=policy.created_at,
        rules=[PolicyRuleResponse.model_validate(r) for r in rules],
    )


@router.get("/agent/{agent_id}", response_model=list[PolicyResponse])
async def list_policies_for_agent(agent_id: UUID, db: AsyncSession = Depends(get_db)):
    """List all policies for an agent."""
    result = await db.execute(select(Policy).where(Policy.agent_id == agent_id))
    policies = result.scalars().all()

    response = []
    for policy in policies:
        rules_result = await db.execute(select(PolicyRule).where(PolicyRule.policy_id == policy.id))
        rules = rules_result.scalars().all()
        response.append(PolicyResponse(
            id=policy.id,
            agent_id=policy.agent_id,
            name=policy.name,
            description=policy.description,
            is_active=policy.is_active,
            created_at=policy.created_at,
            rules=[PolicyRuleResponse.model_validate(r) for r in rules],
        ))

    return response


@router.post("/check", response_model=PolicyCheckResponse)
async def check_policy(payload: PolicyCheckRequest, db: AsyncSession = Depends(get_db)):
    """Check if an agent is allowed to perform an action.

    This is the core policy enforcement endpoint. Services call this
    before allowing an agent to take an action.
    """
    agent = await get_agent(db, payload.agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    decision = await evaluate_policy(
        db,
        agent_id=payload.agent_id,
        resource=payload.resource,
        action=payload.action,
        amount=payload.amount,
    )

    # Record audit log
    audit_decision = AuditDecision.allowed if decision.allowed else AuditDecision.denied
    await log_action(
        db,
        agent_id=payload.agent_id,
        owner=agent.owner,
        action=payload.action,
        resource=payload.resource,
        decision=audit_decision,
        details={"reason": decision.reason, "amount": payload.amount},
    )

    # Record reputation event
    if decision.allowed:
        await record_event(db, payload.agent_id, "policy_compliance")
    else:
        await record_event(db, payload.agent_id, "policy_violation", decision.reason)

    return PolicyCheckResponse(
        allowed=decision.allowed,
        reason=decision.reason,
        requires_approval=decision.requires_approval,
        matched_rule_id=decision.matched_rule_id,
    )
