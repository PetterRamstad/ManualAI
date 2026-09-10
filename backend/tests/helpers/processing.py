from app.models.manual import Manual
from sqlalchemy.orm import Session


class SuccessfulDocumentProcessor:
    def __init__(self) -> None:
        self.processed_manuals: list[Manual] = []

    def process(
        self,
        db: Session,
        manual: Manual,
    ) -> None:
        del db

        self.processed_manuals.append(manual)


class FailingDocumentProcessor:
    def __init__(
        self,
        error_message: str,
    ) -> None:
        self.error_message = error_message

    def process(
        self,
        db: Session,
        manual: Manual,
    ) -> None:
        del db
        del manual

        raise RuntimeError(self.error_message)
