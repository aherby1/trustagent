"""Tests for policy engine and endpoints."""

import pytest


@pytest.mark.asyncio
async def test_create_policy_and_check_allowed(client):
    # Register agent
    reg = await client.post("/agents/", json={
        "name": "policy-bot",
        "owner": "policy-org",
    })
    agent_id = reg.json()["agent"]["id"]

    # Create policy
    policy_resp = await client.post("/policies/", json={
        "agent_id": agent_id,
        "name": "support-policy",
        "rules": [
            {"resource": "tickets", "action": "read", "effect": "allow"},
            {"resource": "tickets", "action": "write", "effect": "allow"},
            {"resource": "billing", "action": "*", "effect": "deny"},
        ],
    })
    assert policy_resp.status_code == 201
    assert len(policy_resp.json()["rules"]) == 3

    # Check allowed action
    check = await client.post("/policies/check", json={
        "agent_id": agent_id,
        "resource": "tickets",
        "action": "read",
    })
    assert check.status_code == 200
    assert check.json()["allowed"] is True

    # Check denied action
    check2 = await client.post("/policies/check", json={
        "agent_id": agent_id,
        "resource": "billing",
        "action": "read",
    })
    assert check2.status_code == 200
    assert check2.json()["allowed"] is False


@pytest.mark.asyncio
async def test_spending_limit(client):
    reg = await client.post("/agents/", json={
        "name": "spend-bot",
        "owner": "spend-org",
    })
    agent_id = reg.json()["agent"]["id"]

    await client.post("/policies/", json={
        "agent_id": agent_id,
        "name": "spending-policy",
        "rules": [
            {"resource": "payments", "action": "execute", "effect": "allow", "max_amount": 5000},
        ],
    })

    # Under limit
    r1 = await client.post("/policies/check", json={
        "agent_id": agent_id,
        "resource": "payments",
        "action": "execute",
        "amount": 3000,
    })
    assert r1.json()["allowed"] is True

    # Over limit
    r2 = await client.post("/policies/check", json={
        "agent_id": agent_id,
        "resource": "payments",
        "action": "execute",
        "amount": 10000,
    })
    assert r2.json()["allowed"] is False


@pytest.mark.asyncio
async def test_default_deny(client):
    reg = await client.post("/agents/", json={
        "name": "no-policy-bot",
        "owner": "deny-org",
    })
    agent_id = reg.json()["agent"]["id"]

    # No policies = denied
    check = await client.post("/policies/check", json={
        "agent_id": agent_id,
        "resource": "anything",
        "action": "read",
    })
    assert check.json()["allowed"] is False
