"""Policy engine: evaluates whether an agent action is permitted."""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.policy import Policy, PolicyRule, PolicyEffect


class PolicyDecision:
    def __init__(self, allowed: bool, reason: str, requires_approval: bool = False, matched_rule_id: Optional[UUID] = None):
        self.allowed = allowed
        self.reason = reason
        self.requires_approval = requires_approval
        self.matched_rule_id = matched_rule_id


async def evaluate_policy(
    db: AsyncSession,
    agent_id: UUID,
    resource: str,
    action: str,
    amount: Optional[int] = None,
) -> PolicyDecision:
    """Evaluate all active policies for an agent against a requested action.

    Default deny: if no explicit allow rule matches, the action is denied.
    Deny rules take precedence over allow rules.
    """
    # Get all active policies for this agent
    policies_result = await db.execute(
        select(Policy).where(Policy.agent_id == agent_id, Policy.is_active == True)
    )
    policies = policies_result.scalars().all()

    if not policies:
        return PolicyDecision(allowed=False, reason="No policies found for agent")

    policy_ids = [p.id for p in policies]

    # Get all rules for these policies
    rules_result = await db.execute(
        select(PolicyRule).where(PolicyRule.policy_id.in_(policy_ids))
    )
    rules = rules_result.scalars().all()

    if not rules:
        return PolicyDecision(allowed=False, reason="No rules defined in policies")

    # Check for explicit deny first (deny takes precedence)
    for rule in rules:
        if _rule_matches(rule, resource, action) and rule.effect == PolicyEffect.deny:
            return PolicyDecision(
                allowed=False,
                reason=f"Denied by rule: {resource}/{action}",
                matched_rule_id=rule.id,
            )

    # Check for explicit allow
    for rule in rules:
        if _rule_matches(rule, resource, action) and rule.effect == PolicyEffect.allow:
            # Check spending limit
            if amount is not None and rule.max_amount is not None:
                if amount > rule.max_amount:
                    return PolicyDecision(
                        allowed=False,
                        reason=f"Amount {amount} exceeds limit {rule.max_amount}",
                        matched_rule_id=rule.id,
                    )

            return PolicyDecision(
                allowed=True,
                reason=f"Allowed by rule: {resource}/{action}",
                requires_approval=rule.requires_approval,
                matched_rule_id=rule.id,
            )

    # Default deny
    return PolicyDecision(allowed=False, reason=f"No matching rule for {resource}/{action}")


def _rule_matches(rule: PolicyRule, resource: str, action: str) -> bool:
    """Check if a rule matches the requested resource and action.

    Supports wildcard '*' for both resource and action.
    """
    resource_match = rule.resource == "*" or rule.resource == resource
    action_match = rule.action == "*" or rule.action == action
    return resource_match and action_match
