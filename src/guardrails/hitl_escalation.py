"""
Human-in-the-Loop (HITL) Escalation
Routes high-risk interactions to human caseworkers with full context.
"""

import logging
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone

from src.agent.intents import RiskLevel, classify_risk

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class EscalationDecision:
    should_escalate: bool
    reason: str
    risk_level: RiskLevel
    escalation_id: str | None = None
    confidence_below_threshold: bool = False


@dataclass
class EscalationPackage:
    escalation_id: str
    timestamp: str
    citizen_intent: str
    conversation_history: list[dict]
    risk_level: str
    reason: str
    suggested_action: str


# Keywords that trigger automatic escalation
ESCALATION_KEYWORDS = [
    "appeal", "denied", "denial", "rejected", "unfair",
    "complaint", "discrimination", "lawyer", "attorney", "legal",
    "emergency", "homeless", "danger", "abuse", "threat",
    "supervisor", "manager", "human", "real person", "speak to someone",
]

# Confidence threshold — below this, escalate
CONFIDENCE_THRESHOLD = 0.6


class HITLEscalation:
    """Determines when to escalate to a human caseworker."""

    def assess_risk(self, user_input: str, intent: str = "", agent_confidence: float = 1.0) -> EscalationDecision:
        """Assess whether the current interaction should be escalated."""
        reasons = []

        # Check intent risk level
        risk = classify_risk(intent)
        if risk in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            reasons.append(f"High-risk intent detected: {intent}")

        # Check for escalation keywords
        input_lower = user_input.lower()
        matched_keywords = [kw for kw in ESCALATION_KEYWORDS if kw in input_lower]
        if matched_keywords:
            reasons.append(f"Escalation keywords: {', '.join(matched_keywords)}")

        # Check agent confidence
        if agent_confidence < CONFIDENCE_THRESHOLD:
            reasons.append(f"Agent confidence below threshold: {agent_confidence:.2f} < {CONFIDENCE_THRESHOLD}")

        should_escalate = len(reasons) > 0

        return EscalationDecision(
            should_escalate=should_escalate,
            reason="; ".join(reasons) if reasons else "No escalation needed",
            risk_level=risk,
            escalation_id=str(uuid.uuid4())[:8] if should_escalate else None,
            confidence_below_threshold=agent_confidence < CONFIDENCE_THRESHOLD,
        )

    def create_escalation_package(
        self,
        decision: EscalationDecision,
        conversation_history: list[dict],
        intent: str,
    ) -> EscalationPackage:
        """Create a context package for the human caseworker."""
        return EscalationPackage(
            escalation_id=decision.escalation_id or str(uuid.uuid4())[:8],
            timestamp=datetime.now(timezone.utc).isoformat(),
            citizen_intent=intent,
            conversation_history=conversation_history,
            risk_level=decision.risk_level.value,
            reason=decision.reason,
            suggested_action=self._suggest_action(decision.risk_level),
        )

    @staticmethod
    def _suggest_action(risk_level: RiskLevel) -> str:
        """Suggest initial action for the caseworker."""
        actions = {
            RiskLevel.LOW: "Review conversation context and respond normally",
            RiskLevel.MEDIUM: "Review eligibility details and verify with citizen",
            RiskLevel.HIGH: "Priority review — citizen may need appeal assistance or complaint resolution",
            RiskLevel.CRITICAL: "Immediate attention — potential safety concern or emergency situation",
        }
        return actions.get(risk_level, "Review conversation context")
