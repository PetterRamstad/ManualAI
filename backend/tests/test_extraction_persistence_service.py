from app.extraction.models import ExtractionPage, ExtractionResult
from app.models.extracted_document import ExtractedDocument
from app.models.extracted_page import ExtractedPage
from app.models.manual import Manual
from app.services.extraction_persistence_service import (
    ExtractionPersistenceService,
)
from sqlalchemy import select
from sqlalchemy.orm import Session


def create_manual() -> Manual:
    return Manual(
        original_filename="manual.pdf",
        stored_filename="stored-manual.pdf",
        file_path="manuals/stored-manual.pdf",
        mime_type="application/pdf",
        file_size=1024,
        title="Test Manual",
        status="uploaded",
    )


def test_create_persists_single_page(
    db_session: Session,
) -> None:
    manual = create_manual()

    db_session.add(manual)
    db_session.flush()

    extraction = ExtractionResult(
        pages=(
            ExtractionPage(
                page_number=1,
                text="First page",
            ),
        ),
    )

    service = ExtractionPersistenceService(db_session)

    document = service.create(
        manual,
        extraction,
    )

    assert document.id is not None
    assert document.manual == manual

    assert len(document.pages) == 1

    page = document.pages[0]

    assert page.page_number == 1
    assert page.text == "First page"

    persisted_document = db_session.scalar(select(ExtractedDocument))

    assert persisted_document is not None
    assert persisted_document.manual_id == manual.id

    persisted_page = db_session.scalar(select(ExtractedPage))

    assert persisted_page is not None
    assert persisted_page.page_number == 1
    assert persisted_page.text == "First page"


def test_create_persists_multiple_pages(
    db_session: Session,
) -> None:
    manual = create_manual()

    db_session.add(manual)
    db_session.flush()

    extraction = ExtractionResult(
        pages=(
            ExtractionPage(
                page_number=1,
                text="First",
            ),
            ExtractionPage(
                page_number=2,
                text="Second",
            ),
            ExtractionPage(
                page_number=3,
                text="Third",
            ),
        ),
    )

    service = ExtractionPersistenceService(db_session)

    document = service.create(
        manual,
        extraction,
    )

    assert len(document.pages) == 3

    pages = db_session.scalars(
        select(ExtractedPage).order_by(
            ExtractedPage.page_number,
        )
    ).all()

    assert [page.page_number for page in pages] == [
        1,
        2,
        3,
    ]

    assert [page.text for page in pages] == [
        "First",
        "Second",
        "Third",
    ]


def test_create_persists_empty_extraction(
    db_session: Session,
) -> None:
    manual = create_manual()

    db_session.add(manual)
    db_session.flush()

    extraction = ExtractionResult(
        pages=(),
    )

    service = ExtractionPersistenceService(db_session)

    document = service.create(
        manual,
        extraction,
    )

    assert document.id is not None
    assert document.pages == []

    pages = db_session.scalars(select(ExtractedPage)).all()

    assert pages == []


def test_create_returns_populated_document(
    db_session: Session,
) -> None:
    manual = create_manual()

    db_session.add(manual)
    db_session.flush()

    extraction = ExtractionResult(
        pages=(
            ExtractionPage(
                page_number=1,
                text="Content",
            ),
        ),
    )

    service = ExtractionPersistenceService(db_session)

    document = service.create(
        manual,
        extraction,
    )

    assert document.id is not None

    assert len(document.pages) == 1

    page = document.pages[0]

    assert page.id is not None
    assert page.page_number == 1
    assert page.text == "Content"

def test_replace_replaces_existing_extraction(
    db_session: Session,
) -> None:
    manual = create_manual()

    db_session.add(manual)
    db_session.flush()

    service = ExtractionPersistenceService(db_session)

    service.create(
        manual,
        ExtractionResult(
            pages=(
                ExtractionPage(
                    page_number=1,
                    text="Old page",
                ),
            ),
        ),
    )

    replacement = service.replace(
        manual,
        ExtractionResult(
            pages=(
                ExtractionPage(
                    page_number=1,
                    text="New page",
                ),
                ExtractionPage(
                    page_number=2,
                    text="Second page",
                ),
            ),
        ),
    )

    documents = db_session.scalars(
        select(ExtractedDocument)
    ).all()

    assert len(documents) == 1

    pages = db_session.scalars(
        select(ExtractedPage).order_by(
            ExtractedPage.page_number,
        )
    ).all()

    assert len(pages) == 2

    assert pages[0].text == "New page"
    assert pages[1].text == "Second page"

    assert replacement.id == documents[0].id