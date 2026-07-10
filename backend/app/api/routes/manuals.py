from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
from app.models.manual import Manual
from app.schemas.manual import ManualResponse
from app.services.exceptions import (
    EmptyFileError,
    FileTooLargeError,
    InvalidPDFError,
)
from app.services.manual_service import (
    create_manual,
    delete_manual,
    get_manual,
    get_manual_file_path,
    get_manuals,
)

router = APIRouter(
    prefix="/manuals",
    tags=["manuals"],
)

settings = get_settings()

DatabaseSession = Annotated[Session, Depends(get_db)]

@router.get(
    "/{manual_id}",
    response_model=ManualResponse,
)
def retrieve_manual(
    manual_id: int,
    db: DatabaseSession,
) -> Manual:
    manual = get_manual(
        db=db,
        manual_id=manual_id,
    )

    if manual is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manual not found.",
        )

    return manual

@router.get(
    "",
    response_model=list[ManualResponse],
)
def list_manuals(
    db: DatabaseSession,
) -> list[Manual]:
    return get_manuals(db)

@router.post(
    "",
    response_model=ManualResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_manual(
    file: Annotated[UploadFile, File()],
    db: DatabaseSession,
    title: Annotated[str | None, Form()] = None,
) -> Manual:
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must have a filename.",
        )

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only PDF files are supported.",
        )

    try:
        return create_manual(
            db=db,
            file=file,
            title=title,
            upload_directory=settings.upload_directory,
            max_upload_size=settings.max_upload_size_mb * 1024 * 1024,
        )

    except EmptyFileError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except InvalidPDFError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=str(exc),
        ) from exc

    except FileTooLargeError as exc:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=str(exc),
        ) from exc
    
@router.get(
    "/{manual_id}/download",
    response_class=FileResponse,
)
def download_manual(
    manual_id: int,
    db: DatabaseSession,
) -> FileResponse:
    manual = get_manual(
        db=db,
        manual_id=manual_id,
    )

    if manual is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manual not found.",
        )

    file_path = get_manual_file_path(manual)

    if not file_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manual file not found.",
        )

    return FileResponse(
        path=file_path,
        media_type=manual.mime_type,
        filename=manual.original_filename,
    )
        
@router.delete(
    "/{manual_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_manual(
    manual_id: int,
    db: DatabaseSession,
) -> None:
    manual = get_manual(
        db=db,
        manual_id=manual_id,
    )

    if manual is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manual not found.",
        )

    delete_manual(
        db=db,
        manual=manual,
    )