import logging
from pathlib import Path
from typing import Protocol

logger = logging.getLogger(__name__)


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
        logger.info(
            "Placeholder document processing started: file_path=%s",
            file_path,
        )

        if not file_path.is_file():
            raise FileNotFoundError(f"Manual file does not exist: {file_path}")

        logger.info(
            "Placeholder document processing completed: file_path=%s",
            file_path,
        )
