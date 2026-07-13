from app.background.task_runner import BackgroundTask


class FakeBackgroundTaskRunner:
    def __init__(self) -> None:
        self.tasks: list[BackgroundTask] = []

    def submit(
        self,
        task: BackgroundTask,
    ) -> None:
        self.tasks.append(task)

    def shutdown(self) -> None:
        pass
