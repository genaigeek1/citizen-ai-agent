"""
Knowledge Base — Policy Document RAG
Retrieves relevant policy information to ground agent responses.
"""

import json
import logging
from dataclasses import dataclass
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PolicyResult:
    query: str
    answer: str
    source: str
    confidence: float
    document_id: str


def search_policy_kb(
    query: str,
    program: str | None = None,
    state: str | None = None,
) -> list[PolicyResult]:
    """
    Search the policy knowledge base for relevant information.

    In production, this uses Vertex AI Search for RAG over policy documents.
    The knowledge base contains official program guides, eligibility rules,
    application instructions, and FAQ documents.

    Args:
        query: Natural language question about policy
        program: Optional program filter (medicaid, snap, etc.)
        state: Optional state filter

    Returns:
        List of relevant policy results with citations
    """
    # In production: Vertex AI Search query against indexed policy documents
    # For demo: load from sample policy documents
    sample_path = Path(__file__).parent.parent.parent / "data" / "sample" / "policy_documents.json"

    if sample_path.exists():
        with open(sample_path) as f:
            policies = json.load(f)

        results = []
        query_lower = query.lower()
        for doc in policies:
            # Simple keyword matching for demo
            if any(kw in query_lower for kw in doc.get("keywords", [])):
                if program and doc.get("program", "").lower() != program.lower():
                    continue
                results.append(PolicyResult(
                    query=query,
                    answer=doc["content"],
                    source=doc["source"],
                    confidence=0.85,
                    document_id=doc["id"],
                ))

        return results[:3]  # Top 3 results

    return [PolicyResult(
        query=query,
        answer="I don't have specific policy information for this question. "
               "Please contact your local agency office for assistance.",
        source="N/A",
        confidence=0.0,
        document_id="",
    )]
