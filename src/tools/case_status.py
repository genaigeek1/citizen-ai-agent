"""
Case Status Lookup
Retrieves application and case status from the agency backend.
"""

from dataclasses import dataclass
from datetime import date


@dataclass
class CaseStatusResult:
    case_id: str
    program: str
    status: str          # SUBMITTED, IN_REVIEW, APPROVED, DENIED, PENDING_DOCS
    submitted_date: str
    last_updated: str
    next_action: str
    estimated_completion: str | None = None


def lookup_case_status(
    case_id: str,
    ssn_last4: str | None = None,
) -> CaseStatusResult:
    """
    Look up the status of a benefit application or case.

    Args:
        case_id: The case or application reference number
        ssn_last4: Last 4 digits of SSN for verification (optional)

    Returns:
        CaseStatusResult with current status and next steps
    """
    # In production, this queries the agency CRM/case management system
    # For demo, return a representative response
    return CaseStatusResult(
        case_id=case_id,
        program="Medicaid",
        status="IN_REVIEW",
        submitted_date="2025-05-15",
        last_updated="2025-06-10",
        next_action="Your application is currently being reviewed by a caseworker. "
                     "No action is needed from you at this time.",
        estimated_completion="Within 45 days of submission (by June 29, 2025)",
    )
