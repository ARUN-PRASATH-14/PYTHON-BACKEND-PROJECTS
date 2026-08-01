from datetime import datetime, timezone
from pydantic import BaseModel, Field

class NotificationSchema(BaseModel):
    user_id: str
    type: str  # new_message, presence, reaction
    title: str
    message: str
    data: dict = Field(default_factory=dict)
    is_read: bool = False
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
