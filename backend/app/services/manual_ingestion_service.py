from pathlib import Path

from app.models.manual import Manual
from app.models.processing_job import ProcessingJob
from app.processing.runtime import ProcessingRuntime
from app.services.manual_service import create_manual
from app.services.processing_service import create_processing_job
from fastapi import UploadFile
from sqlalchemy.orm import Session


def ingest_manual(
    db: Session,
    file: UploadFile,
    title: str | None,
    upload_directory: Path,
    max_upload_size: int,
    processing_runtime: ProcessingRuntime,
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

        processing_job = create_processing_job(
            db=db,
            manual_id=manual.id,
        )

        db.commit()

        db.refresh(manual)
        db.refresh(processing_job)

    except Exception:
        db.rollback()

        if manual is not None:
            Path(manual.file_path).unlink(
                missing_ok=True,
            )

        raise

    processing_runtime.submit(
        processing_job.id,
    )

    return manual
