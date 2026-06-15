"""
Intent Classification
Defines the set of intents the Citizen AI Agent can handle,
with associated slot requirements and risk levels.
"""

from dataclasses import dataclass, field
from enum import Enum


class RiskLevel(Enum):
    LOW = "low"           # General info, no PII
    MEDIUM = "medium"     # Eligibility checks, case lookups
    HIGH = "high"         # Appeals, denials, complaints
    CRITICAL = "critical" # Legal issues, immediate safety


@dataclass
class Intent:
    name: str
    description: str
    required_slots: list[str]
    optional_slots: list[str] = field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.LOW
    requires_auth: bool = False
    hitl_eligible: bool = False


INTENTS = {
    "eligibility_check": Intent(
        name="eligibility_check",
        description="Check estimated eligibility for a government benefit program",
        required_slots=["program", "monthly_income", "household_size", "state"],
        optional_slots=["age", "pregnant", "disability", "citizenship_status"],
        risk_level=RiskLevel.MEDIUM,
    ),
    "case_status": Intent(
        name="case_status",
        description="Look up the status of an existing application or case",
        required_slots=["case_id"],
        optional_slots=["ssn_last4"],
        risk_level=RiskLevel.MEDIUM,
        requires_auth=True,
    ),
    "application_help": Intent(
        name="application_help",
        description="Help with filling out or understanding an application",
        required_slots=["program"],
        optional_slots=["state"],
        risk_level=RiskLevel.LOW,
    ),
    "policy_question": Intent(
        name="policy_question",
        description="Answer a question about program policies or requirements",
        required_slots=["question"],
        risk_level=RiskLevel.LOW,
    ),
    "appeal_or_denial": Intent(
        name="appeal_or_denial",
        description="Citizen is asking about an appeal or denied application",
        required_slots=["case_id", "program"],
        risk_level=RiskLevel.HIGH,
        requires_auth=True,
        hitl_eligible=True,
    ),
    "complaint": Intent(
        name="complaint",
        description="Citizen wants to file a complaint or report an issue",
        required_slots=["description"],
        risk_level=RiskLevel.HIGH,
        hitl_eligible=True,
    ),
    "office_info": Intent(
        name="office_info",
        description="Find office locations, hours, or contact information",
        required_slots=["state"],
        optional_slots=["county", "program"],
        risk_level=RiskLevel.LOW,
    ),
    "language_assistance": Intent(
        name="language_assistance",
        description="Citizen needs help in a language other than English",
        required_slots=["target_language"],
        risk_level=RiskLevel.LOW,
    ),
}


def classify_risk(intent_name: str) -> RiskLevel:
    """Get the risk level for a given intent."""
    intent = INTENTS.get(intent_name)
    return intent.risk_level if intent else RiskLevel.MEDIUM


def requires_hitl(intent_name: str) -> bool:
    """Check if an intent requires HITL escalation."""
    intent = INTENTS.get(intent_name)
    return intent.hitl_eligible if intent else False
