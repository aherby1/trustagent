"""Reputation engine: manages agent trust scores based on behavior."""

# Event types and their default score impacts
REPUTATION_EVENTS = {
    "auth_success": {"delta": 1, "description": "Successful authentication"},
    "auth_failure": {"delta": -3, "description": "Failed authentication attempt"},
    "replay_attack": {"delta": -10, "description": "Replay attack detected"},
    "policy_violation": {"delta": -5, "description": "Policy violation"},
    "policy_compliance": {"delta": 1, "description": "Action within policy"},
    "abuse_report": {"delta": -20, "description": "Abuse report filed"},
    "anomaly_detected": {"delta": -7, "description": "Anomalous behavior detected"},
    "manual_boost": {"delta": 10, "description": "Manual trust boost by admin"},
    "manual_penalty": {"delta": -10, "description": "Manual trust penalty by admin"},
}


def calculate_new_score(current_score: int, delta: int, min_score: int = 0, max_score: int = 100) -> int:
    """Calculate a new trust score, clamped to [min_score, max_score]."""
    return max(min_score, min(max_score, current_score + delta))


def get_risk_level(trust_score: int) -> str:
    """Map a trust score to a risk level."""
    if trust_score >= 80:
        return "low"
    elif trust_score >= 50:
        return "medium"
    elif trust_score >= 20:
        return "high"
    else:
        return "critical"


def should_throttle(trust_score: int) -> bool:
    """Determine if an agent should be throttled based on trust score."""
    return trust_score < 30


def should_block(trust_score: int) -> bool:
    """Determine if an agent should be blocked based on trust score."""
    return trust_score < 10
