from pathlib import Path
from typing import Protocol


class DocumentProcessor(Protocol):
    def process(
        self,
        file_path: Path,
    ) -> None: ...


class PlaceholderDocumentProcessor:
    def process(
        self,
        file_path: Path,
    ) -> None:
        if not file_path.is_file():
            raise FileNotFoundError(f"Manual file does not exist: {file_path}")
