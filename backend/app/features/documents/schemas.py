from datetime import datetime
from pydantic import BaseModel, ConfigDict


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    content_type: str
    size_bytes: int
    status: str
    error: str | None = None
    chunk_count: int
    uploaded_at: datetime
    processed_at: datetime | None = None
