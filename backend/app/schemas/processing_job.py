from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.processing_job import ProcessingStatus


class ProcessingJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    manual_id: int
    status: ProcessingStatus
    error_message: str | None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
