from typing import Protocol


class ProcessingJobSubmitter(Protocol):
    def submit(
        self,
        processing_job_id: int,
    ) -> None: ...
