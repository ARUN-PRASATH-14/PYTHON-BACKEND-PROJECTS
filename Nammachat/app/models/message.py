from datetime import datetime, timezone
from typing import Optional, List, Dict
from pydantic import BaseModel, Field

class MessageAttachment(BaseModel):
    file_id: str
    original_name: str
    file_url: str
    file_type: str  # image, pdf, docx, code, archive, etc.
    file_size_formatted: str

class MessageSendRequest(BaseModel):
    receiver: str
    content: str
    reply_to_id: Optional[str] = None
    attachment: Optional[MessageAttachment] = None

class MessageEditRequest(BaseModel):
    content: str

class MessageReactionRequest(BaseModel):
    emoji: str

class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    sender: str
    receiver: str
    content: str
    timestamp: str
    is_edited: bool = False
    is_deleted: bool = False
    reply_to: Optional[Dict] = None
    attachment: Optional[Dict] = None
    reactions: Dict[str, List[str]] = Field(default_factory=dict)
    delivered: bool = True
    seen: bool = False

class MessageInDB(BaseModel):
    conversation_id: str
    sender: str
    receiver: str
    content: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    is_edited: bool = False
    is_deleted: bool = False
    reply_to: Optional[Dict] = None
    attachment: Optional[Dict] = None
    reactions: Dict[str, List[str]] = Field(default_factory=dict)
    delivered: bool = True
    seen: bool = False
