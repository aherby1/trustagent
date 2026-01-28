# TrustAgent Specification

## Overview

TrustAgent is an Agent Trust Layer that provides identity, authentication, permissions, reputation, and audit trails for AI agents.

## System Components

### 1. Agent Identity (Passports)

Each agent receives:
- Unique UUID
- Owner (organization or user)
- Ed25519 keypair (public key stored, private key returned once at registration)
- Declared capabilities
- Status: `active`, `suspended`, `revoked`
- Trust score: 0-100

### 2. Cryptographic Authentication

Every agent request must be:
- Signed using Ed25519
- Timestamped (ISO 8601, within 5-minute window)
- Nonce-protected (unique per request, prevents replay)

Signed message format: `{timestamp}:{nonce}:{body}`

### 3. Policy Engine

Policies contain rules with:
- **Resource**: what the rule applies to (e.g., `tickets`, `billing`, `payments`)
- **Action**: what operation (e.g., `read`, `write`, `execute`, `delete`)
- **Effect**: `allow` or `deny`
- **max_amount**: optional spending limit (in cents)
- **rate_limit**: optional requests per minute
- **requires_approval**: boolean flag for human-in-the-loop

Evaluation logic:
1. Deny rules take precedence over allow rules
2. If no matching rule, default is **deny**
3. Spending limits are checked for allow rules with `max_amount`

### 4. Reputation & Risk Scoring

Trust score: 0-100, starting at 50.

| Event | Score Delta |
|---|---|
| auth_success | +1 |
| auth_failure | -3 |
| replay_attack | -10 |
| policy_violation | -5 |
| policy_compliance | +1 |
| abuse_report | -20 |
| anomaly_detected | -7 |

Risk levels:
- 80-100: low risk
- 50-79: medium risk
- 20-49: high risk
- 0-19: critical risk

Enforcement:
- Score < 30: throttled
- Score < 10: blocked

### 5. Audit Layer

Every policy check produces an audit log with:
- Agent ID, owner
- Action, resource
- Decision (allowed/denied/flagged)
- Risk score
- Timestamp
- Additional details (JSON)

## API Endpoints

### Agents
- `POST /agents/` - Register agent, returns passport + private key
- `GET /agents/{id}` - Get agent passport
- `GET /agents/owner/{owner}` - List agents by owner
- `PATCH /agents/{id}/status` - Update agent status

### Authentication
- `POST /auth/verify` - Verify a signed request

### Policies
- `POST /policies/` - Create a policy with rules
- `GET /policies/agent/{id}` - List policies for agent
- `POST /policies/check` - Evaluate if action is permitted

### Reputation
- `GET /reputation/{id}` - Get trust score and event history
- `GET /reputation/{id}/risk` - Get risk assessment

### Audit
- `GET /audit/` - Query audit logs (filter by agent_id, owner, decision)

### Health
- `GET /health` - Service health check

## Tech Stack

- **API**: FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0 (async)
- **Migrations**: Alembic
- **Crypto**: PyNaCl (Ed25519)
- **Testing**: pytest + httpx
