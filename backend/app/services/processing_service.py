from datetime import UTC, datetime

from app.models.processing_job import (
    ProcessingJob,
    ProcessingStatus,
)
from sqlalchemy import select
from sqlalchemy.orm import Session


def utc_now() -> datetime:
    return datetime.now(UTC)


def get_latest_processing_job(
    db: Session,
    manual_id: int,
) -> ProcessingJob | None:
    statement = (
        select(ProcessingJob)
        .where(ProcessingJob.manual_id == manual_id)
        .order_by(
            ProcessingJob.created_at.desc(),
            ProcessingJob.id.desc(),
        )
        .limit(1)
    )

    return db.scalar(statement)


def create_processing_job(
    db: Session,
    manual_id: int,
) -> ProcessingJob:
    processing_job = ProcessingJob(
        manual_id=manual_id,
        status=ProcessingStatus.PENDING,
    )

    db.add(processing_job)
    db.flush()

    return processing_job


def get_recoverable_processing_jobs(
    db: Session,
) -> list[ProcessingJob]:
    statement = (
        select(ProcessingJob)
        .where(
            ProcessingJob.status.in_(
                [
                    ProcessingStatus.PENDING,
                    ProcessingStatus.PROCESSING,
                ]
            )
        )
        .order_by(ProcessingJob.id)
    )

    return list(db.scalars(statement))


def reset_processing_job(
    db: Session,
    processing_job: ProcessingJob,
) -> None:
    processing_job.status = ProcessingStatus.PENDING
    processing_job.started_at = None
    processing_job.completed_at = None
    processing_job.error_message = None

    db.flush()


def mark_job_processing(
    db: Session,
    processing_job: ProcessingJob,
) -> None:
    processing_job.status = ProcessingStatus.PROCESSING
    processing_job.started_at = utc_now()
    processing_job.error_message = None

    db.commit()


def mark_job_completed(
    db: Session,
    processing_job: ProcessingJob,
) -> None:
    processing_job.status = ProcessingStatus.COMPLETED
    processing_job.completed_at = utc_now()

    db.commit()


def mark_job_failed(
    db: Session,
    processing_job: ProcessingJob,
    error_message: str,
) -> None:
    processing_job.status = ProcessingStatus.FAILED
    processing_job.completed_at = utc_now()
    processing_job.error_message = error_message

    db.commit()
