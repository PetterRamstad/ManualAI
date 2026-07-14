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
        logger.info(
            "Processing job started: job_id=%s",
            processing_job_id,
        )

        with self._session_factory() as db:
            processing_job = db.get(
                ProcessingJob,
                processing_job_id,
            )

            if processing_job is None:
                logger.warning(
                    "Processing job not found: job_id=%s",
                    processing_job_id,
                )
                return

            manual = processing_job.manual

            logger.info(
                "Processing manual: job_id=%s manual_id=%s filename=%s",
                processing_job.id,
                manual.id,
                manual.original_filename,
            )

            try:
                mark_job_processing(
                    db=db,
                    processing_job=processing_job,
                )

                logger.info(
                    "Processing job status changed: job_id=%s status=processing",
                    processing_job.id,
                )

                file_path = Path(manual.file_path)

                self._document_processor.process(
                    file_path=file_path,
                )

                mark_job_completed(
                    db=db,
                    processing_job=processing_job,
                )

                logger.info(
                    "Processing job completed: job_id=%s manual_id=%s",
                    processing_job.id,
                    manual.id,
                )

            except Exception as exc:
                logger.exception(
                    "Processing job failed: job_id=%s manual_id=%s error=%s",
                    processing_job.id,
                    manual.id,
                    exc,
                )

                db.rollback()

                mark_job_failed(
                    db=db,
                    processing_job=processing_job,
                    error_message=str(exc),
                )
