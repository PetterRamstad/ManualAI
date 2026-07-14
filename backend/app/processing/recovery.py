import logging

from sqlalchemy.orm import Session, sessionmaker

from app.models.processing_job import ProcessingStatus
from app.processing.submission import ProcessingJobSubmitter
from app.services.processing_service import (
    get_recoverable_processing_jobs,
    reset_processing_job,
)

logger = logging.getLogger(__name__)


class ProcessingRecoveryService:
    def __init__(
        self,
        session_factory: sessionmaker[Session],
        processing_runtime: ProcessingJobSubmitter,
    ) -> None:
        self._session_factory = session_factory
        self._processing_runtime = processing_runtime

    def recover(self) -> None:
        logger.info("Checking for recoverable processing jobs")

        with self._session_factory() as db:
            processing_jobs = get_recoverable_processing_jobs(
                db=db,
            )

            if not processing_jobs:
                logger.info("No recoverable processing jobs found")
                return

            logger.info(
                "Found recoverable processing jobs: count=%s",
                len(processing_jobs),
            )

            job_ids: list[int] = []

            for processing_job in processing_jobs:
                if processing_job.status == ProcessingStatus.PROCESSING:
                    logger.warning(
                        "Resetting interrupted processing job: job_id=%s manual_id=%s",
                        processing_job.id,
                        processing_job.manual_id,
                    )

                    reset_processing_job(
                        db=db,
                        processing_job=processing_job,
                    )

                else:
                    logger.info(
                        "Recovering pending processing job: job_id=%s manual_id=%s",
                        processing_job.id,
                        processing_job.manual_id,
                    )

                job_ids.append(processing_job.id)

            db.commit()

            logger.info(
                "Recoverable processing jobs committed: count=%s",
                len(job_ids),
            )

        for job_id in job_ids:
            logger.info(
                "Resubmitting recovered processing job: job_id=%s",
                job_id,
            )

            self._processing_runtime.submit(job_id)

        logger.info(
            "Processing recovery completed: recovered_count=%s",
            len(job_ids),
        )
