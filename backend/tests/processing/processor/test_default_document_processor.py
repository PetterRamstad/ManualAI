from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from app.extraction.errors import PDFExtractionError
from app.extraction.models import (
    ExtractionPage,
    ExtractionResult,
)
from app.models.manual import Manual
from app.processing.default_document_processor import (
    DefaultDocumentProcessor,
)
from sqlalchemy.orm import Session
from tests.processing.chunking.fake_chunker import FakeChunker


@pytest.fixture
def manual() -> Manual:
    manual = Manual()
    manual.file_path = str(Path("manuals") / "manual.pdf")
    return manual


@pytest.fixture
def extraction_result() -> ExtractionResult:
    return ExtractionResult(
        pages=(
            ExtractionPage(
                page_number=1,
                text="Page one",
            ),
        ),
    )


@pytest.fixture
def extractor() -> Mock:
    return Mock()


@pytest.fixture
def chunker() -> FakeChunker:
    return FakeChunker()


@pytest.fixture
def db() -> Mock:
    return Mock(spec=Session)


@pytest.fixture
def processor(
    extractor: Mock,
    chunker: FakeChunker,
) -> DefaultDocumentProcessor:
    return DefaultDocumentProcessor(
        extractor=extractor,
        chunker=chunker,
    )


def test_process_extracts_pdf(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    with patch(
        "app.processing.default_document_processor.ExtractionPersistenceService"
    ):
        processor.process(
            db=db,
            manual=manual,
        )

    extractor.extract.assert_called_once_with(
        Path(manual.file_path),
    )


def test_process_persists_extraction(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    with patch(
        "app.processing.default_document_processor.ExtractionPersistenceService"
    ) as persistence_cls:
        persistence = persistence_cls.return_value

        processor.process(
            db=db,
            manual=manual,
        )

    persistence.replace.assert_called_once_with(
        manual=manual,
        extraction=extraction_result,
    )


def test_process_returns_none(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    with patch(
        "app.processing.default_document_processor.ExtractionPersistenceService"
    ):
        result = processor.process(
            db=db,
            manual=manual,
        )

    assert result is None


def test_process_propagates_extraction_error(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    db: Mock,
    manual: Manual,
) -> None:
    extractor.extract.side_effect = PDFExtractionError("Extraction failed.")

    with patch(
        "app.processing.default_document_processor.ExtractionPersistenceService"
    ) as persistence_cls:
        persistence = persistence_cls.return_value

        with pytest.raises(PDFExtractionError):
            processor.process(
                db=db,
                manual=manual,
            )

    persistence.replace.assert_not_called()


def test_process_propagates_persistence_error(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    with patch(
        "app.processing.default_document_processor.ExtractionPersistenceService"
    ) as persistence_cls:
        persistence = persistence_cls.return_value
        persistence.replace.side_effect = RuntimeError("Persistence failed.")

        with pytest.raises(RuntimeError):
            processor.process(
                db=db,
                manual=manual,
            )


def test_process_calls_services_once(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    with patch(
        "app.processing.default_document_processor.ExtractionPersistenceService"
    ) as persistence_cls:
        persistence = persistence_cls.return_value

        processor.process(
            db=db,
            manual=manual,
        )

    assert extractor.extract.call_count == 1
    assert persistence.replace.call_count == 1


def test_process_calls_chunker(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    chunker: FakeChunker,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    with patch(
        "app.processing.default_document_processor.ExtractionPersistenceService"
    ):
        processor.process(
            db=db,
            manual=manual,
        )

    assert chunker.calls == [extraction_result]


def test_process_propagates_chunking_error(
    extractor: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    chunker = FakeChunker(exception=RuntimeError("Chunking failed."))

    processor = DefaultDocumentProcessor(
        extractor=extractor,
        chunker=chunker,
    )

    with patch(
        "app.processing.default_document_processor.ExtractionPersistenceService"
    ):
        with pytest.raises(RuntimeError, match="Chunking failed."):
            processor.process(
                db=db,
                manual=manual,
            )
