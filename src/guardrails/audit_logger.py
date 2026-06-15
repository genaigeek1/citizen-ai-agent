"""
Audit Logger
Archives every agent interaction for compliance, review, and improvement.
Aligned with NIST AI RMF GOVERN function.
"""

import json
import logging
import uuid
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AuditLogger:
    """Logs all agent interactions for audit trail and compliance."""

    def __init__(self, project: str | None = None, dataset: str = "citizen_ai"):
        self.project = project
        self.dataset = dataset
        self._local_log: list[dict] = []

    def create_session(self) -> str:
        """Create a new conversation session with a unique ID."""
        session_id = str(uuid.uuid4())
        self._log_event("session_start", {"session_id": session_id})
        return session_id

    def log_interaction(
        self,
        session_id: str,
        user_input: str,
        agent_response: str,
        intent: str = "",
        tools_used: list[str] | None = None,
        guardrail_results: dict | None = None,
        escalated: bool = False,
        metadata: dict | None = None,
    ):
        """Log a single interaction turn."""
        record = {
            "session_id": session_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_input_length": len(user_input),  # Don't log raw PII
            "agent_response_length": len(agent_response),
            "intent": intent,
            "tools_used": tools_used or [],
            "guardrail_results": guardrail_results or {},
            "escalated": escalated,
            "metadata": metadata or {},
        }

        self._local_log.append(record)

        # In production: write to BigQuery audit table
        if self.project:
            self._write_to_bigquery(record)

        logger.info("Audit: session=%s intent=%s tools=%s escalated=%s",
                     session_id, intent, tools_used, escalated)

    def log_guardrail_trigger(
        self,
        session_id: str,
        guardrail_name: str,
        trigger_reason: str,
        action_taken: str,
    ):
        """Log when a guardrail is triggered."""
        self._log_event("guardrail_trigger", {
            "session_id": session_id,
            "guardrail": guardrail_name,
            "reason": trigger_reason,
            "action": action_taken,
        })

    def get_session_log(self, session_id: str) -> list[dict]:
        """Retrieve all logged events for a session."""
        return [r for r in self._local_log if r.get("session_id") == session_id]

    def _log_event(self, event_type: str, data: dict):
        """Log a generic event."""
        record = {
            "event_type": event_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **data,
        }
        self._local_log.append(record)
        logger.debug("Audit event: %s", event_type)

    def _write_to_bigquery(self, record: dict):
        """Write audit record to BigQuery (production)."""
        try:
            from google.cloud import bigquery

            client = bigquery.Client(project=self.project)
            table_ref = f"{self.project}.{self.dataset}.audit_log"
            client.insert_rows_json(table_ref, [record])
        except Exception as e:
            logger.error("Failed to write audit log to BigQuery: %s", e)
