"""TrustAgent: Agent Trust Layer API."""

from fastapi import FastAPI

from app.api import agents, auth, policies, reputation, audit

app = FastAPI(
    title="TrustAgent",
    description="Identity, permissions, and reputation for AI agents.",
    version="0.1.0",
)

app.include_router(agents.router)
app.include_router(auth.router)
app.include_router(policies.router)
app.include_router(reputation.router)
app.include_router(audit.router)


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "trustagent"}
