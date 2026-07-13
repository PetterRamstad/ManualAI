import logging
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Protocol

logger = logging.getLogger(__name__)


type BackgroundTask = Callable[[], None]


class BackgroundTaskRunner(Protocol):
    def submit(
        self,
        task: BackgroundTask,
    ) -> None: ...

    def shutdown(self) -> None: ...


class InProcessBackgroundTaskRunner:
    def __init__(
        self,
        max_workers: int = 2,
    ) -> None:
        self._executor = ThreadPoolExecutor(
            max_workers=max_workers,
            thread_name_prefix="manualai-worker",
        )

    def submit(
        self,
        task: BackgroundTask,
    ) -> None:
        future = self._executor.submit(task)

        future.add_done_callback(
            self._handle_task_result,
        )

    def shutdown(self) -> None:
        self._executor.shutdown(wait=True)

    @staticmethod
    def _handle_task_result(
        future: Future[None],
    ) -> None:
        exception = future.exception()

        if exception is not None:
            logger.error(
                "Background task failed",
                exc_info=exception,
            )
