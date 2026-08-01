from datetime import datetime, timezone
from pydantic import BaseModel, Field

class FileMetadata(BaseModel):
    file_id: str
    original_name: str
    stored_name: str
    file_path: str
    file_url: str
    file_type: str
    file_extension: str
    file_size: int
    file_size_formatted: str
    uploaded_by: str
    uploaded_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
