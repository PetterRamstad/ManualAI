import logging
from functools import partial

from app.background.task_runner import BackgroundTaskRunner
from app.processing.orchestrator import ProcessingOrchestrator

logger = logging.getLogger(__name__)


class ProcessingRuntime:
    def __init__(
        self,
        task_runner: BackgroundTaskRunner,
        orchestrator: ProcessingOrchestrator,
    ) -> None:
        self._task_runner = task_runner
        self._orchestrator = orchestrator

    @property
    def task_runner(self) -> BackgroundTaskRunner:
        return self._task_runner

    @property
    def orchestrator(self) -> ProcessingOrchestrator:
        return self._orchestrator

    def submit(
        self,
        processing_job_id: int,
    ) -> None:
        logger.info(
            "Submitting processing job: job_id=%s",
            processing_job_id,
        )

        task = partial(
            self._orchestrator.process_job,
            processing_job_id,
        )

        self._task_runner.submit(task)

        logger.info(
            "Processing job submitted: job_id=%s",
            processing_job_id,
        )

    def shutdown(self) -> None:
        logger.info("Shutting down processing runtime")

        self._task_runner.shutdown()

        logger.info("Processing runtime shut down")
