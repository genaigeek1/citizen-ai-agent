"""
Session Manager
Manages conversation state across multi-turn interactions.
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ConversationTurn:
    role: str             # "user" or "agent"
    content: str
    timestamp: str
    intent: str = ""
    tools_used: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


@dataclass
class SessionState:
    session_id: str
    created_at: str
    turns: list[ConversationTurn] = field(default_factory=list)
    collected_slots: dict = field(default_factory=dict)
    current_intent: str = ""
    current_program: str = ""
    language: str = "en"
    authenticated: bool = False
    escalated: bool = False


class SessionManager:
    """Manages conversation state for multi-turn citizen interactions."""

    def __init__(self):
        self.sessions: dict[str, SessionState] = {}

    def create_session(self, session_id: str) -> SessionState:
        """Create a new conversation session."""
        state = SessionState(
            session_id=session_id,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self.sessions[session_id] = state
        return state

    def get_session(self, session_id: str) -> SessionState | None:
        """Retrieve an existing session."""
        return self.sessions.get(session_id)

    def add_turn(self, session_id: str, role: str, content: str, **kwargs):
        """Add a conversation turn to the session."""
        session = self.sessions.get(session_id)
        if not session:
            return

        turn = ConversationTurn(
            role=role,
            content=content,
            timestamp=datetime.now(timezone.utc).isoformat(),
            **kwargs,
        )
        session.turns.append(turn)

    def update_slots(self, session_id: str, slots: dict):
        """Update collected slot values for the session."""
        session = self.sessions.get(session_id)
        if session:
            session.collected_slots.update(slots)

    def get_missing_slots(self, session_id: str, required: list[str]) -> list[str]:
        """Return slots that still need to be collected."""
        session = self.sessions.get(session_id)
        if not session:
            return required
        return [s for s in required if s not in session.collected_slots]

    def get_conversation_context(self, session_id: str, max_turns: int = 10) -> list[dict]:
        """Get recent conversation history for context."""
        session = self.sessions.get(session_id)
        if not session:
            return []
        return [
            {"role": t.role, "content": t.content}
            for t in session.turns[-max_turns:]
        ]
