# TrustAgent

Identity, permissions, and reputation for AI agents.

## What is this?

TrustAgent is an Agent Trust Layer — a platform that gives AI agents verifiable identities, enforces permission policies, tracks reputation through trust scores, and maintains audit trails for every action.

Think of it as **Auth0 + IAM + a credit bureau for autonomous software**.

## Core Components

| Component | Description |
|---|---|
| **Agent Passports** | Unique identity with Ed25519 keypair, owner, capabilities, status |
| **Signed Authentication** | Every request signed with Ed25519, timestamped, nonce-protected |
| **Policy Engine** | Resource/action rules with allow/deny, spending limits, approval gates |
| **Reputation Scoring** | Trust score (0-100) that changes based on behavior |
| **Audit Logs** | Immutable record of every action, decision, and risk assessment |

## Quick Start

### Prerequisites
- Python 3.12+
- PostgreSQL 16+ (or Docker)

### Setup

```bash
# Start database
docker-compose up -d db

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

### Run the demo

```bash
# Python demo (full walkthrough with crypto signing)
python demo/golden_path.py

# curl demo (simpler, no signing)
bash demo/golden_path.sh
```

### Run tests

```bash
pip install aiosqlite
pytest tests/ -v
```

## API Overview

```
POST   /agents/              Register agent → passport + private key
GET    /agents/{id}          Get agent passport
PATCH  /agents/{id}/status   Suspend or revoke agent

POST   /auth/verify          Verify signed request (replay-protected)

POST   /policies/            Create policy with rules
POST   /policies/check       Check if action is permitted

GET    /reputation/{id}      Trust score + event history
GET    /reputation/{id}/risk Risk assessment

GET    /audit/               Query audit logs
GET    /health               Health check
```

## How It Works

1. **Register** an agent → receive a passport with a private key (shown once)
2. **Sign** every request with the private key (Ed25519)
3. **Verify** requests on the server (timestamp, nonce, signature)
4. **Create policies** defining what each agent can do
5. **Check permissions** before every action
6. **Track reputation** — good behavior builds trust, bad behavior reduces it
7. **Audit everything** — full trail of who did what and whether it was allowed

## Project Structure

```
app/
├── main.py              FastAPI application
├── config.py            Settings
├── database.py          Async SQLAlchemy engine
├── models/              Database models
│   ├── agent.py         Agent identity
│   ├── policy.py        Policies and rules
│   ├── audit.py         Audit logs
│   └── reputation.py    Reputation events
├── schemas/             Pydantic request/response models
├── api/                 API route handlers
│   ├── agents.py        Agent passport CRUD
│   ├── auth.py          Signed request verification
│   ├── policies.py      Policy management + enforcement
│   ├── reputation.py    Trust scores + risk
│   └── audit.py         Audit log queries
├── core/                Business logic
│   ├── crypto.py        Ed25519 signing/verification
│   ├── policy_engine.py Policy evaluation
│   └── reputation_engine.py Trust scoring
└── services/            Service layer
    ├── agent_service.py
    ├── audit_service.py
    └── reputation_service.py
```
