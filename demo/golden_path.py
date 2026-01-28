#!/usr/bin/env python3
"""
Golden Path Demo: End-to-end demonstration of the Agent Trust Layer.

This script demonstrates:
1. Registering an agent (getting a passport)
2. Authenticating with a signed request
3. Creating a policy with rules
4. Checking a permitted action (allowed)
5. Checking a denied action (blocked)
6. Replaying a request (replay attack detected)
7. Checking reputation and risk score

Usage:
    Ensure the server is running: uvicorn app.main:app --reload
    Then run: python demo/golden_path.py
"""

import json
import sys
import uuid
from datetime import datetime, timezone

import httpx

BASE = "http://localhost:8000"

# We import crypto locally to sign requests
sys.path.insert(0, ".")
from app.core.crypto import sign_message


def main():
    client = httpx.Client(base_url=BASE)

    print("=" * 60)
    print("  TrustAgent - Golden Path Demo")
    print("=" * 60)

    # --- Step 1: Register Agent ---
    print("\n[1] Registering agent...")
    reg = client.post("/agents/", json={
        "name": "demo-support-bot",
        "owner": "acme-corp",
        "description": "Customer support agent for Acme Corp",
        "capabilities": ["reset_password", "read_tickets", "send_email"],
    })
    reg.raise_for_status()
    data = reg.json()
    agent_id = data["agent"]["id"]
    private_key = data["private_key"]
    print(f"    Agent ID:    {agent_id}")
    print(f"    Public Key:  {data['agent']['public_key'][:32]}...")
    print(f"    Trust Score: {data['agent']['trust_score']}")
    print(f"    Status:      {data['agent']['status']}")
    print(f"    Private Key: {private_key[:16]}... (store securely, shown once)")

    # --- Step 2: Authenticate with signed request ---
    print("\n[2] Sending signed request...")
    timestamp = datetime.now(timezone.utc).isoformat()
    nonce = uuid.uuid4().hex
    body = json.dumps({"action": "read", "resource": "tickets"})
    message = f"{timestamp}:{nonce}:{body}"
    signature = sign_message(message, private_key)

    auth_resp = client.post("/auth/verify", json={
        "agent_id": agent_id,
        "signature": signature,
        "timestamp": timestamp,
        "nonce": nonce,
        "body": body,
    })
    auth_resp.raise_for_status()
    print(f"    Valid:  {auth_resp.json()['valid']}")
    print(f"    Reason: {auth_resp.json()['reason']}")

    # --- Step 3: Create policy ---
    print("\n[3] Creating policy...")
    policy_resp = client.post("/policies/", json={
        "agent_id": agent_id,
        "name": "support-agent-policy",
        "description": "Defines what the support bot can and cannot do",
        "rules": [
            {"resource": "tickets", "action": "read", "effect": "allow"},
            {"resource": "tickets", "action": "write", "effect": "allow"},
            {"resource": "passwords", "action": "reset", "effect": "allow"},
            {"resource": "payments", "action": "execute", "effect": "allow", "max_amount": 5000},
            {"resource": "billing", "action": "*", "effect": "deny"},
            {"resource": "admin", "action": "*", "effect": "deny"},
        ],
    })
    policy_resp.raise_for_status()
    print(f"    Policy:  {policy_resp.json()['name']}")
    print(f"    Rules:   {len(policy_resp.json()['rules'])} rules created")

    # --- Step 4: Check allowed action ---
    print("\n[4] Checking allowed action (read tickets)...")
    check1 = client.post("/policies/check", json={
        "agent_id": agent_id,
        "resource": "tickets",
        "action": "read",
    })
    check1.raise_for_status()
    print(f"    Allowed: {check1.json()['allowed']}")
    print(f"    Reason:  {check1.json()['reason']}")

    # --- Step 5: Check denied action ---
    print("\n[5] Checking denied action (access billing)...")
    check2 = client.post("/policies/check", json={
        "agent_id": agent_id,
        "resource": "billing",
        "action": "read",
    })
    check2.raise_for_status()
    print(f"    Allowed: {check2.json()['allowed']}")
    print(f"    Reason:  {check2.json()['reason']}")

    # --- Step 6: Spending limit check ---
    print("\n[6] Checking spending limit ($30 payment vs $50 limit)...")
    check3 = client.post("/policies/check", json={
        "agent_id": agent_id,
        "resource": "payments",
        "action": "execute",
        "amount": 3000,
    })
    check3.raise_for_status()
    print(f"    Allowed: {check3.json()['allowed']}")

    print("\n    Checking over-limit ($100 payment)...")
    check4 = client.post("/policies/check", json={
        "agent_id": agent_id,
        "resource": "payments",
        "action": "execute",
        "amount": 10000,
    })
    check4.raise_for_status()
    print(f"    Allowed: {check4.json()['allowed']}")
    print(f"    Reason:  {check4.json()['reason']}")

    # --- Step 7: Replay attack ---
    print("\n[7] Attempting replay attack (same nonce)...")
    replay = client.post("/auth/verify", json={
        "agent_id": agent_id,
        "signature": signature,
        "timestamp": timestamp,
        "nonce": nonce,
        "body": body,
    })
    replay.raise_for_status()
    print(f"    Valid:  {replay.json()['valid']}")
    print(f"    Reason: {replay.json()['reason']}")

    # --- Step 8: Check reputation ---
    print("\n[8] Checking reputation...")
    rep = client.get(f"/reputation/{agent_id}")
    rep.raise_for_status()
    print(f"    Trust Score: {rep.json()['trust_score']}")
    print(f"    Events:      {len(rep.json()['recent_events'])} recorded")

    # --- Step 9: Risk assessment ---
    print("\n[9] Risk assessment...")
    risk = client.get(f"/reputation/{agent_id}/risk")
    risk.raise_for_status()
    print(f"    Risk Level: {risk.json()['risk_level']}")
    print(f"    Throttled:  {risk.json()['throttled']}")
    print(f"    Blocked:    {risk.json()['blocked']}")

    # --- Step 10: Audit trail ---
    print("\n[10] Audit trail...")
    audit = client.get(f"/audit/?agent_id={agent_id}")
    audit.raise_for_status()
    logs = audit.json()
    print(f"    Total entries: {len(logs)}")
    for log in logs[:5]:
        print(f"    - [{log['decision']}] {log['action']} on {log['resource']}")

    print("\n" + "=" * 60)
    print("  Demo complete. All systems operational.")
    print("=" * 60)


if __name__ == "__main__":
    main()
