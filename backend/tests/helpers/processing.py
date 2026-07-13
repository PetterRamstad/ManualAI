from pathlib import Path


class SuccessfulDocumentProcessor:
    def __init__(self) -> None:
        self.processed_files: list[Path] = []

    def process(
        self,
        file_path: Path,
    ) -> None:
        self.processed_files.append(file_path)


class FailingDocumentProcessor:
    def __init__(
        self,
        error_message: str = "Processing failed",
    ) -> None:
        self.error_message = error_message

    def process(
        self,
        file_path: Path,
    ) -> None:
        _ = file_path

        raise RuntimeError(self.error_message)
