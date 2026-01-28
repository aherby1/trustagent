"""Tests for signed request authentication."""

import uuid
from datetime import datetime, timezone

import pytest

from app.core.crypto import sign_message


@pytest.mark.asyncio
async def test_valid_signed_request(client):
    # Register agent
    reg = await client.post("/agents/", json={
        "name": "auth-bot",
        "owner": "auth-org",
    })
    agent_id = reg.json()["agent"]["id"]
    private_key = reg.json()["private_key"]

    # Build signed request
    timestamp = datetime.now(timezone.utc).isoformat()
    nonce = uuid.uuid4().hex
    body = '{"action": "read", "resource": "tickets"}'
    message = f"{timestamp}:{nonce}:{body}"
    signature = sign_message(message, private_key)

    response = await client.post("/auth/verify", json={
        "agent_id": agent_id,
        "signature": signature,
        "timestamp": timestamp,
        "nonce": nonce,
        "body": body,
    })
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is True
    assert data["reason"] == "Authenticated"


@pytest.mark.asyncio
async def test_invalid_signature(client):
    reg = await client.post("/agents/", json={
        "name": "bad-sig-bot",
        "owner": "auth-org",
    })
    agent_id = reg.json()["agent"]["id"]

    timestamp = datetime.now(timezone.utc).isoformat()
    nonce = uuid.uuid4().hex
    body = '{"action": "read"}'

    response = await client.post("/auth/verify", json={
        "agent_id": agent_id,
        "signature": "0" * 128,  # fake signature
        "timestamp": timestamp,
        "nonce": nonce,
        "body": body,
    })
    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert "Invalid signature" in response.json()["reason"]


@pytest.mark.asyncio
async def test_replay_attack_blocked(client):
    reg = await client.post("/agents/", json={
        "name": "replay-bot",
        "owner": "auth-org",
    })
    agent_id = reg.json()["agent"]["id"]
    private_key = reg.json()["private_key"]

    timestamp = datetime.now(timezone.utc).isoformat()
    nonce = uuid.uuid4().hex
    body = '{"action": "read"}'
    message = f"{timestamp}:{nonce}:{body}"
    signature = sign_message(message, private_key)

    payload = {
        "agent_id": agent_id,
        "signature": signature,
        "timestamp": timestamp,
        "nonce": nonce,
        "body": body,
    }

    # First request succeeds
    r1 = await client.post("/auth/verify", json=payload)
    assert r1.json()["valid"] is True

    # Replay with same nonce fails
    r2 = await client.post("/auth/verify", json=payload)
    assert r2.json()["valid"] is False
    assert "replay" in r2.json()["reason"].lower()


@pytest.mark.asyncio
async def test_suspended_agent_rejected(client):
    reg = await client.post("/agents/", json={
        "name": "suspended-bot",
        "owner": "auth-org",
    })
    agent_id = reg.json()["agent"]["id"]
    private_key = reg.json()["private_key"]

    # Suspend the agent
    await client.patch(f"/agents/{agent_id}/status", json={"status": "suspended"})

    timestamp = datetime.now(timezone.utc).isoformat()
    nonce = uuid.uuid4().hex
    body = '{}'
    message = f"{timestamp}:{nonce}:{body}"
    signature = sign_message(message, private_key)

    response = await client.post("/auth/verify", json={
        "agent_id": agent_id,
        "signature": signature,
        "timestamp": timestamp,
        "nonce": nonce,
        "body": body,
    })
    assert response.json()["valid"] is False
    assert "suspended" in response.json()["reason"]
