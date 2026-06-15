"""
Slot Definitions and Validation
Defines typed slots for agent tool parameters with validation rules.
"""

from dataclasses import dataclass
from enum import Enum

US_STATES = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY", "DC",
}

SUPPORTED_PROGRAMS = {
    "medicaid", "chip", "snap", "tanf", "wic",
    "housing", "childcare", "liheap", "unemployment",
}


@dataclass
class ValidationResult:
    valid: bool
    error: str = ""
    sanitized_value: object = None


def validate_income(value: float) -> ValidationResult:
    """Validate monthly income."""
    if value < 0:
        return ValidationResult(False, "Income cannot be negative")
    if value > 100_000:
        return ValidationResult(False, "Monthly income seems unusually high. Please verify.")
    return ValidationResult(True, sanitized_value=round(value, 2))


def validate_household_size(value: int) -> ValidationResult:
    """Validate household size."""
    if value < 1:
        return ValidationResult(False, "Household size must be at least 1")
    if value > 20:
        return ValidationResult(False, "Household size seems unusually large. Please verify.")
    return ValidationResult(True, sanitized_value=value)


def validate_state(value: str) -> ValidationResult:
    """Validate US state code."""
    normalized = value.upper().strip()
    if normalized not in US_STATES:
        return ValidationResult(False, f"'{value}' is not a recognized US state code")
    return ValidationResult(True, sanitized_value=normalized)


def validate_program(value: str) -> ValidationResult:
    """Validate program name."""
    normalized = value.lower().strip()
    if normalized not in SUPPORTED_PROGRAMS:
        return ValidationResult(
            False,
            f"'{value}' is not a supported program. Available: {', '.join(sorted(SUPPORTED_PROGRAMS))}"
        )
    return ValidationResult(True, sanitized_value=normalized)


def validate_case_id(value: str) -> ValidationResult:
    """Validate case ID format."""
    sanitized = value.strip().upper()
    if len(sanitized) < 5:
        return ValidationResult(False, "Case ID seems too short. Please check the number.")
    return ValidationResult(True, sanitized_value=sanitized)


def validate_ssn_last4(value: str) -> ValidationResult:
    """Validate last 4 digits of SSN — never accept full SSN."""
    digits = "".join(c for c in value if c.isdigit())
    if len(digits) > 4:
        return ValidationResult(
            False,
            "For your privacy, please only provide the last 4 digits of your SSN."
        )
    if len(digits) != 4:
        return ValidationResult(False, "Please provide exactly 4 digits.")
    return ValidationResult(True, sanitized_value=digits)
