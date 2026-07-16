from pathlib import Path
from unittest.mock import Mock

import pytest

from app.models.manual import Manual
from app.services.implementations.default_document_processor import (
    DefaultDocumentProcessor,
)
from backend.app.extraction.errors import PDFExtractionError
from backend.app.extraction.models import ExtractionPage, ExtractionResult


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
def persistence() -> Mock:
    return Mock()


@pytest.fixture
def processor(
    extractor: Mock,
    persistence: Mock,
) -> DefaultDocumentProcessor:
    return DefaultDocumentProcessor(
        extractor=extractor,
        persistence=persistence,
    )


def test_process_extracts_pdf(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    processor.process(manual)

    extractor.extract.assert_called_once_with(manual.file_path)


def test_process_persists_extraction(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    persistence: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    processor.process(manual)

    persistence.replace.assert_called_once_with(
        manual=manual,
        extraction=extraction_result,
    )


def test_process_returns_none(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    result = processor.process(manual)

    assert result is None


def test_process_propagates_extraction_error(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    persistence: Mock,
    manual: Manual,
) -> None:
    extractor.extract.side_effect = PDFExtractionError(
        "Extraction failed."
    )

    with pytest.raises(PDFExtractionError):
        processor.process(manual)

    persistence.replace.assert_not_called()


def test_process_propagates_persistence_error(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    persistence: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    persistence.replace.side_effect = RuntimeError(
        "Persistence failed."
    )

    with pytest.raises(RuntimeError):
        processor.process(manual)


def test_process_calls_services_once(
    processor: DefaultDocumentProcessor,
    extractor: Mock,
    persistence: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    processor.process(manual)

    assert extractor.extract.call_count == 1
    assert persistence.replace.call_count == 1