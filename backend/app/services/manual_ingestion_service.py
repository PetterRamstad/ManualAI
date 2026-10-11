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

    try:
        manual = create_manual(
            db=db,
            file=file,
            title=title,
            upload_directory=upload_directory,
            max_upload_size=max_upload_size,
        )
        processing_job = create_processing_job(db=db, manual_id=manual.id)
        db.commit()
        db.refresh(manual)
        db.refresh(processing_job)
    except Exception:
        db.rollback()
        logger.exception("Manual ingestion failed: filename=%s", file.filename)
        if manual is not None:
            try:
                Path(manual.file_path).unlink(missing_ok=True)
            except OSError:
                logger.exception(
                    "Failed to clean up uploaded file after database failure: "
                    "manual_id=%s",
                    manual.id,
                )
        raise

    # The database commit is the durable record of work to do. If in-process
    # submission fails, keep the pending job for startup recovery and return a
    # clear error rather than deleting the manual or pretending it was queued.
    try:
        processing_runtime.submit(processing_job.id)
    except Exception:
        logger.exception(
            "Processing submission failed; job remains pending for recovery: "
            "manual_id=%s job_id=%s",
            manual.id,
            processing_job.id,
        )
        raise

    logger.info(
        "Manual ingestion completed: manual_id=%s job_id=%s",
        manual.id,
        processing_job.id,
    )
    return manual
