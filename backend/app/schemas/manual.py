from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ManualResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    stored_filename: str
    mime_type: str
    file_size: int
    title: str | None
    status: str
    created_at: datetime
    updated_at: datetime
