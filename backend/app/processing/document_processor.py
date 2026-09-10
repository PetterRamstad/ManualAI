from typing import Protocol

from sqlalchemy.orm import Session

from app.models.manual import Manual


class DocumentProcessor(Protocol):
    """Coordinates the processing of an uploaded manual.

    Implementations orchestrate extraction and persistence while
    allowing domain-specific exceptions to propagate to the caller.
    """

    def process(
        self,
        db: Session,
        manual: Manual,
    ) -> None:
        """Process a manual within the caller's transaction."""
        ...
