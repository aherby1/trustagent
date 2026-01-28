"""Tests for reputation and risk scoring."""

import pytest


@pytest.mark.asyncio
async def test_reputation_after_auth(client):
    reg = await client.post("/agents/", json={
        "name": "rep-bot",
        "owner": "rep-org",
    })
    agent_id = reg.json()["agent"]["id"]

    # Initial trust score
    rep = await client.get(f"/reputation/{agent_id}")
    assert rep.status_code == 200
    assert rep.json()["trust_score"] == 50


@pytest.mark.asyncio
async def test_risk_assessment(client):
    reg = await client.post("/agents/", json={
        "name": "risk-bot",
        "owner": "risk-org",
    })
    agent_id = reg.json()["agent"]["id"]

    risk = await client.get(f"/reputation/{agent_id}/risk")
    assert risk.status_code == 200
    data = risk.json()
    assert data["risk_level"] == "medium"  # score 50 = medium
    assert data["throttled"] is False
    assert data["blocked"] is False
