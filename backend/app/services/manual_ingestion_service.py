import logging
from pathlib import Path

from app.models.manual import Manual
from app.models.processing_job import ProcessingJob
from app.processing.submission import ProcessingJobSubmitter
from app.services.manual_service import create_manual
from app.services.processing_service import create_processing_job
from fastapi import UploadFile
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def ingest_manual(
    db: Session,
    file: UploadFile,
    title: str | None,
    upload_directory: Path,
    max_upload_size: int,
    processing_runtime: ProcessingJobSubmitter,
) -> Manual:
    manual: Manual | None = None
    processing_job: ProcessingJob | None = None

    logger.info(
        "Manual ingestion started: filename=%s",
        file.filename,
    )

    try:
        manual = create_manual(
            db=db,
            file=file,
            title=title,
            upload_directory=upload_directory,
            max_upload_size=max_upload_size,
        )

        logger.info(
            "Manual staged for persistence: manual_id=%s filename=%s",
            manual.id,
            manual.original_filename,
        )

        processing_job = create_processing_job(
            db=db,
            manual_id=manual.id,
        )

        logger.info(
            "Processing job staged for persistence: job_id=%s manual_id=%s",
            processing_job.id,
            manual.id,
        )

        db.commit()

        db.refresh(manual)
        db.refresh(processing_job)

        logger.info(
            "Manual ingestion committed: manual_id=%s job_id=%s",
            manual.id,
            processing_job.id,
        )

    except Exception:
        db.rollback()

        logger.exception(
            "Manual ingestion failed: filename=%s",
            file.filename,
        )

        if manual is not None:
            file_path = Path(manual.file_path)

            file_path.unlink(
                missing_ok=True,
            )

            logger.info(
                "Removed uploaded file after ingestion failure: file_path=%s",
                file_path,
            )

        raise

    processing_runtime.submit(
        processing_job.id,
    )

    logger.info(
        "Manual ingestion completed: manual_id=%s job_id=%s",
        manual.id,
        processing_job.id,
    )

    return manual
