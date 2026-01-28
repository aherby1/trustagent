"""Tests for agent identity (passport) endpoints."""

import pytest


@pytest.mark.asyncio
async def test_register_agent(client):
    response = await client.post("/agents/", json={
        "name": "support-bot",
        "owner": "acme-corp",
        "description": "Customer support agent",
        "capabilities": ["reset_password", "read_tickets"],
    })
    assert response.status_code == 201
    data = response.json()
    assert data["agent"]["name"] == "support-bot"
    assert data["agent"]["owner"] == "acme-corp"
    assert data["agent"]["status"] == "active"
    assert data["agent"]["trust_score"] == 50
    assert "private_key" in data
    assert len(data["private_key"]) == 64  # 32 bytes hex


@pytest.mark.asyncio
async def test_get_agent(client):
    # Register first
    reg = await client.post("/agents/", json={
        "name": "test-bot",
        "owner": "test-org",
    })
    agent_id = reg.json()["agent"]["id"]

    # Retrieve
    response = await client.get(f"/agents/{agent_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "test-bot"


@pytest.mark.asyncio
async def test_get_nonexistent_agent(client):
    response = await client.get("/agents/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_agent_status(client):
    reg = await client.post("/agents/", json={
        "name": "revoke-me",
        "owner": "test-org",
    })
    agent_id = reg.json()["agent"]["id"]

    response = await client.patch(f"/agents/{agent_id}/status", json={"status": "suspended"})
    assert response.status_code == 200
    assert response.json()["status"] == "suspended"


@pytest.mark.asyncio
async def test_list_agents_by_owner(client):
    await client.post("/agents/", json={"name": "bot-1", "owner": "multi-org"})
    await client.post("/agents/", json={"name": "bot-2", "owner": "multi-org"})

    response = await client.get("/agents/owner/multi-org")
    assert response.status_code == 200
    assert len(response.json()) == 2
