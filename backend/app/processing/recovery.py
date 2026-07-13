import logging

from sqlalchemy.orm import Session, sessionmaker

from app.models.processing_job import ProcessingStatus
from app.processing.runtime import ProcessingRuntime
from app.services.processing_service import (
    get_recoverable_processing_jobs,
    reset_processing_job,
)

logger = logging.getLogger(__name__)


class ProcessingRecoveryService:
    def __init__(
        self,
        session_factory: sessionmaker[Session],
        processing_runtime: ProcessingRuntime,
    ) -> None:
        self._session_factory = session_factory
        self._processing_runtime = processing_runtime

    def recover(self) -> None:
        with self._session_factory() as db:
            processing_jobs = get_recoverable_processing_jobs(
                db=db,
            )

            job_ids: list[int] = []

            for processing_job in processing_jobs:
                if processing_job.status == ProcessingStatus.PROCESSING:
                    reset_processing_job(
                        db=db,
                        processing_job=processing_job,
                    )

                job_ids.append(processing_job.id)

            db.commit()

        for job_id in job_ids:
            self._processing_runtime.submit(job_id)

        if job_ids:
            logger.info(
                "Recovered %s processing jobs",
                len(job_ids),
            )
