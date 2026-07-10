import logging
from pathlib import Path
from uuid import uuid4

from app.models.manual import Manual
from app.services.exceptions import (
    EmptyFileError,
    FileTooLargeError,
    InvalidPDFError,
)
from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

PDF_SIGNATURE = b"%PDF-"
CHUNK_SIZE = 1024 * 1024

logger = logging.getLogger(__name__)

def create_manual(
    db: Session,
    file: UploadFile,
    title: str | None,
    upload_directory: Path,
    max_upload_size: int,
) -> Manual:
    upload_directory.mkdir(parents=True, exist_ok=True)

    file.file.seek(0)

    signature = file.file.read(len(PDF_SIGNATURE))

    if not signature:
        raise EmptyFileError("Uploaded file is empty.")

    if signature != PDF_SIGNATURE:
        raise InvalidPDFError("Uploaded file is not a valid PDF.")

    file.file.seek(0)

    stored_filename = f"{uuid4()}.pdf"
    file_path = upload_directory / stored_filename

    file_size = 0

    try:
        with file_path.open("wb") as destination:
            while chunk := file.file.read(CHUNK_SIZE):
                file_size += len(chunk)

                if file_size > max_upload_size:
                    raise FileTooLargeError(
                        "Uploaded file exceeds the maximum allowed size."
                    )

                destination.write(chunk)

        manual = Manual(
            original_filename=file.filename,
            stored_filename=stored_filename,
            file_path=str(file_path),
            mime_type=file.content_type,
            file_size=file_size,
            title=title,
            status="uploaded",
        )

        db.add(manual)
        db.commit()
        db.refresh(manual)

        return manual

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise

def get_manuals(db: Session) -> list[Manual]:
    statement = select(Manual).order_by(
        Manual.created_at.desc(),
        Manual.id.desc(),
    )

    return list(db.scalars(statement).all())

def get_manual(
    db: Session,
    manual_id: int,
) -> Manual | None:
    return db.get(Manual, manual_id)

def get_manual_file_path(manual: Manual) -> Path:
    return Path(manual.file_path)

def delete_manual(
    db: Session,
    manual: Manual,
) -> None:
    file_path = Path(manual.file_path)

    try:
        db.delete(manual)
        db.commit()

    except Exception:
        db.rollback()
        raise

    if file_path.is_file():
        try:
            file_path.unlink()
        except OSError:
            logger.exception(
                "Failed to delete manual file: %s",
                file_path,
            )