from datetime import datetime, timezone
from typing import Optional, List
from pydantic import BaseModel, Field

class ConversationSchema(BaseModel):
    conversation_id: str  # Format: min(user1, user2)_max(user1, user2)
    participants: List[str] # [user1, user2]
    last_message: Optional[str] = ""
    last_message_sender: Optional[str] = ""
    last_message_timestamp: Optional[str] = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    unread_counts: dict = Field(default_factory=dict) # {"user1": 0, "user2": 0}
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class ConversationResponse(BaseModel):
    conversation_id: str
    other_user: dict
    last_message: str
    last_message_sender: str
    last_message_timestamp: str
    unread_count: int
