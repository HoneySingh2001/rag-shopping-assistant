import json
from typing import List
from datetime import datetime

from app.models.schemas import Message


class MemoryService:
    """
    Stores conversation history per session.
    Uses simple in-memory dict (no Redis needed for now).
    
    Each session_id has its own list of messages:
    {
        "abc-123": [Message, Message, Message],
        "xyz-456": [Message, Message],
    }
    """

    def __init__(self):
        self._store: dict = {}          # session_id -> list of messages

    async def get_history(self, session_id: str) -> List[Message]:
        """Get all messages for a session. Returns empty list if new session."""
        return self._store.get(session_id, [])

    async def add_message(self, session_id: str, message: Message):
        """Add one message to a session's history."""
        if session_id not in self._store:
            self._store[session_id] = []
        self._store[session_id].append(message)

    async def clear(self, session_id: str):
        """Delete all history for a session."""
        if session_id in self._store:
            del self._store[session_id]

    def get_all_sessions(self):
        """Return list of all active session IDs."""
        return list(self._store.keys())


# Single instance shared across the whole app
memory_service = MemoryService()