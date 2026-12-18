"""Base agent class with contextual memory and inter-agent messaging."""

from __future__ import annotations

from typing import Any, Dict, List

from src.models import AgentMessage


class BaseAgent:
    """Shared foundation for all specialized factory AI agents."""

    def __init__(self, name: str, role: str) -> None:
        self.name = name
        self.role = role
        self.memory: List[Dict[str, Any]] = []
        self.message_log: List[AgentMessage] = []

    def remember(self, event_type: str, data: Dict[str, Any]) -> None:
        """Store contextual memory (capped to last 50 events)."""
        self.memory.append({"event_type": event_type, "data": data})
        if len(self.memory) > 50:
            self.memory.pop(0)

    def send_message(self, recipient: str, topic: str, payload: Dict[str, Any]) -> AgentMessage:
        """Create a structured agent-to-agent message."""
        msg = AgentMessage(
            sender=self.name,
            recipient=recipient,
            topic=topic,
            payload=payload,
        )
        self.message_log.append(msg)
        return msg
