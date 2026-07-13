from functools import partial

from app.background.task_runner import BackgroundTaskRunner
from app.processing.orchestrator import ProcessingOrchestrator


class ProcessingRuntime:
    def __init__(
        self,
        task_runner: BackgroundTaskRunner,
        orchestrator: ProcessingOrchestrator,
    ) -> None:
        self._task_runner = task_runner
        self._orchestrator = orchestrator

    def submit(
        self,
        processing_job_id: int,
    ) -> None:
        task = partial(
            self._orchestrator.process_job,
            processing_job_id,
        )

        self._task_runner.submit(task)

    def shutdown(self) -> None:
        self._task_runner.shutdown()
