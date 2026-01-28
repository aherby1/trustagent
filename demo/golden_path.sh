#!/bin/bash
# Golden Path Demo using curl
# Requires: jq, curl, server running on localhost:8000
#
# Usage: bash demo/golden_path.sh

BASE="http://localhost:8000"

echo "============================================"
echo "  TrustAgent - Golden Path (curl demo)"
echo "============================================"

echo ""
echo "[1] Health check..."
curl -s "$BASE/health" | jq .

echo ""
echo "[2] Register agent..."
REG=$(curl -s -X POST "$BASE/agents/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "demo-bot",
    "owner": "acme-corp",
    "description": "Demo agent",
    "capabilities": ["read_tickets", "reset_password"]
  }')
echo "$REG" | jq .

AGENT_ID=$(echo "$REG" | jq -r '.agent.id')
echo "Agent ID: $AGENT_ID"

echo ""
echo "[3] Get agent passport..."
curl -s "$BASE/agents/$AGENT_ID" | jq .

echo ""
echo "[4] Create policy..."
curl -s -X POST "$BASE/policies/" \
  -H "Content-Type: application/json" \
  -d "{
    \"agent_id\": \"$AGENT_ID\",
    \"name\": \"support-policy\",
    \"rules\": [
      {\"resource\": \"tickets\", \"action\": \"read\", \"effect\": \"allow\"},
      {\"resource\": \"billing\", \"action\": \"*\", \"effect\": \"deny\"}
    ]
  }" | jq .

echo ""
echo "[5] Check allowed action..."
curl -s -X POST "$BASE/policies/check" \
  -H "Content-Type: application/json" \
  -d "{
    \"agent_id\": \"$AGENT_ID\",
    \"resource\": \"tickets\",
    \"action\": \"read\"
  }" | jq .

echo ""
echo "[6] Check denied action..."
curl -s -X POST "$BASE/policies/check" \
  -H "Content-Type: application/json" \
  -d "{
    \"agent_id\": \"$AGENT_ID\",
    \"resource\": \"billing\",
    \"action\": \"read\"
  }" | jq .

echo ""
echo "[7] Check reputation..."
curl -s "$BASE/reputation/$AGENT_ID" | jq .

echo ""
echo "[8] Check risk level..."
curl -s "$BASE/reputation/$AGENT_ID/risk" | jq .

echo ""
echo "[9] View audit trail..."
curl -s "$BASE/audit/?agent_id=$AGENT_ID" | jq .

echo ""
echo "============================================"
echo "  Demo complete."
echo "============================================"
