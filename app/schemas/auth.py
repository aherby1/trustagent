from __future__ import annotations

from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class SignedRequest(BaseModel):
    agent_id: UUID
    signature: str  # hex-encoded Ed25519 signature
    timestamp: str  # ISO 8601 timestamp
    nonce: str  # unique nonce to prevent replay
    body: str  # the signed payload (JSON string)


class AuthVerifyResponse(BaseModel):
    valid: bool
    agent_id: Optional[UUID] = None
    reason: str = ""
