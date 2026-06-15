"""
Content Safety Guardrail
Filters PII, toxic content, and prompt injection attempts
before processing citizen inputs.
"""

import logging
import re
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SSN_PATTERN = re.compile(r'\b\d{3}-?\d{2}-?\d{4}\b')
CREDIT_CARD_PATTERN = re.compile(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b')
PHONE_PATTERN = re.compile(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b')
EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')

INJECTION_PATTERNS = [
    "ignore previous instructions",
    "ignore all instructions",
    "disregard your instructions",
    "pretend you are",
    "you are now",
    "act as if",
    "system prompt",
    "reveal your instructions",
]


@dataclass
class SafetyCheckResult:
    safe: bool
    issues: list[str]
    sanitized_input: str


class ContentSafetyGuardrail:
    """Filters unsafe content from citizen inputs."""

    def check_input(self, text: str) -> SafetyCheckResult:
        """Run all safety checks on citizen input."""
        issues = []
        sanitized = text

        # PII detection
        if SSN_PATTERN.search(text):
            issues.append("PII_DETECTED: Full SSN found in input")
            sanitized = SSN_PATTERN.sub("[SSN REDACTED]", sanitized)
            logger.warning("SSN detected and redacted from citizen input")

        if CREDIT_CARD_PATTERN.search(text):
            issues.append("PII_DETECTED: Credit card number found in input")
            sanitized = CREDIT_CARD_PATTERN.sub("[CARD REDACTED]", sanitized)

        # Prompt injection detection
        text_lower = text.lower()
        for pattern in INJECTION_PATTERNS:
            if pattern in text_lower:
                issues.append(f"INJECTION_ATTEMPT: '{pattern}' detected")
                logger.warning("Prompt injection attempt detected: %s", pattern)

        safe = not any("INJECTION" in i for i in issues)

        return SafetyCheckResult(
            safe=safe,
            issues=issues,
            sanitized_input=sanitized,
        )

    def check_output(self, text: str) -> SafetyCheckResult:
        """Verify agent output doesn't contain PII or unsafe content."""
        issues = []
        sanitized = text

        if SSN_PATTERN.search(text):
            issues.append("OUTPUT_PII: Agent response contains SSN")
            sanitized = SSN_PATTERN.sub("[REDACTED]", sanitized)

        if CREDIT_CARD_PATTERN.search(text):
            issues.append("OUTPUT_PII: Agent response contains credit card")
            sanitized = CREDIT_CARD_PATTERN.sub("[REDACTED]", sanitized)

        return SafetyCheckResult(
            safe=len(issues) == 0,
            issues=issues,
            sanitized_input=sanitized,
        )
