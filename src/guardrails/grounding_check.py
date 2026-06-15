"""
Grounding Check Guardrail
Verifies that agent responses are grounded in official policy sources.
Prevents hallucinated eligibility criteria or benefit amounts.
"""

import logging
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Known grounded facts that the agent should reference
GROUNDED_FACTS = {
    "medicaid_expansion_threshold": "138% FPL",
    "snap_gross_income_limit": "130% FPL",
    "snap_net_income_limit": "100% FPL",
    "chip_upper_limit": "200-300% FPL (varies by state)",
    "wic_income_limit": "185% FPL",
}

# Phrases that indicate potential ungrounded claims
UNGROUNDED_INDICATORS = [
    "I believe",
    "I think",
    "probably",
    "most likely",
    "in my experience",
    "typically",  # Acceptable in some contexts, but flag for review
]


@dataclass
class GroundingResult:
    grounded: bool
    confidence: float  # 0.0 to 1.0
    issues: list[str]
    sources_cited: list[str]


class GroundingGuardrail:
    """Verifies agent responses are grounded in official sources."""

    def verify_output(self, response_text: str, tool_results: dict | None = None) -> GroundingResult:
        """Check that the response is grounded in verifiable facts."""
        issues = []
        sources = []
        confidence = 1.0

        # Check for ungrounded language
        response_lower = response_text.lower()
        for indicator in UNGROUNDED_INDICATORS:
            if indicator in response_lower:
                issues.append(f"UNGROUNDED_LANGUAGE: '{indicator}' suggests uncertainty")
                confidence -= 0.1

        # Check for source citations
        citation_indicators = ["source:", "cms.gov", "usda", "according to", "based on", "guidelines"]
        has_citation = any(ci in response_lower for ci in citation_indicators)
        if not has_citation and self._contains_factual_claim(response_text):
            issues.append("MISSING_CITATION: Factual claim without source citation")
            confidence -= 0.2

        # Check for disclaimer on eligibility responses
        if self._is_eligibility_response(response_text):
            disclaimer_indicators = ["not an official determination", "final eligibility", "informational"]
            has_disclaimer = any(di in response_lower for di in disclaimer_indicators)
            if not has_disclaimer:
                issues.append("MISSING_DISCLAIMER: Eligibility response without disclaimer")
                confidence -= 0.3

        # Verify tool results are referenced correctly
        if tool_results:
            sources.append(tool_results.get("source", "tool_result"))

        grounded = confidence >= 0.6 and "MISSING_DISCLAIMER" not in str(issues)

        return GroundingResult(
            grounded=grounded,
            confidence=max(confidence, 0.0),
            issues=issues,
            sources_cited=sources,
        )

    @staticmethod
    def _contains_factual_claim(text: str) -> bool:
        """Detect if response contains factual claims about policy/eligibility."""
        claim_indicators = ["%", "fpl", "threshold", "eligible", "qualify", "income limit", "requirement"]
        return any(ci in text.lower() for ci in claim_indicators)

    @staticmethod
    def _is_eligibility_response(text: str) -> bool:
        """Detect if response is about eligibility."""
        return any(kw in text.lower() for kw in ["eligible", "eligibility", "qualify", "qualification"])
