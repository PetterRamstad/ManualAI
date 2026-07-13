import logging
from pathlib import Path

from sqlalchemy.orm import Session, sessionmaker

from app.models.processing_job import ProcessingJob
from app.processing.document_processor import DocumentProcessor
from app.services.processing_service import (
    mark_job_completed,
    mark_job_failed,
    mark_job_processing,
)

logger = logging.getLogger(__name__)


class ProcessingOrchestrator:
    def __init__(
        self,
        session_factory: sessionmaker[Session],
        document_processor: DocumentProcessor,
    ) -> None:
        self._session_factory = session_factory
        self._document_processor = document_processor

    def process_job(
        self,
        processing_job_id: int,
    ) -> None:
        with self._session_factory() as db:
            processing_job = db.get(
                ProcessingJob,
                processing_job_id,
            )

            if processing_job is None:
                logger.error(
                    "Processing job %s does not exist",
                    processing_job_id,
                )
                return

            try:
                mark_job_processing(
                    db=db,
                    processing_job=processing_job,
                )

                file_path = Path(processing_job.manual.file_path)

                self._document_processor.process(
                    file_path=file_path,
                )

                mark_job_completed(
                    db=db,
                    processing_job=processing_job,
                )

            except Exception as exc:
                logger.exception(
                    "Processing job %s failed",
                    processing_job_id,
                )

                db.rollback()

                mark_job_failed(
                    db=db,
                    processing_job=processing_job,
                    error_message=str(exc),
                )
