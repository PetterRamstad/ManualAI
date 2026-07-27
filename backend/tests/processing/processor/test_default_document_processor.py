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
    ManualProcessingPipeline,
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
def embedding_engine() -> Mock:
    return Mock()


@pytest.fixture
def db() -> Mock:
    return Mock(spec=Session)


@pytest.fixture
def processor(
    extractor: Mock,
    chunker: FakeChunker,
    embedding_engine: Mock,
) -> ManualProcessingPipeline:
    return ManualProcessingPipeline(
        extractor=extractor,
        chunker=chunker,
        embedding_engine=embedding_engine,
    )


def test_process_extracts_pdf(
    processor: ManualProcessingPipeline,
    extractor: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    with (
        patch(
            "app.processing.default_document_processor.ExtractionPersistenceService"
        ),
        patch(
            "app.processing.default_document_processor.EmbeddingPersistenceService"
        ),
    ):
        processor.process(
            db=db,
            manual=manual,
        )

    extractor.extract.assert_called_once_with(
        Path(manual.file_path),
    )


def test_process_persists_extraction(
    processor: ManualProcessingPipeline,
    extractor: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    with (
        patch(
            "app.processing.default_document_processor.ExtractionPersistenceService"
        ) as extraction_cls,
        patch(
            "app.processing.default_document_processor.ChunkPersistenceService"
        ),
        patch(
            "app.processing.default_document_processor.EmbeddingPersistenceService"
        ),
    ):
        extraction = extraction_cls.return_value

        extracted_document = Mock()
        extraction.replace.return_value = extracted_document

        processor.process(
            db=db,
            manual=manual,
        )

    extraction.replace.assert_called_once_with(
        manual=manual,
        extraction=extraction_result,
    )


def test_process_returns_none(
    processor: ManualProcessingPipeline,
    extractor: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result

    with (
        patch(
            "app.processing.default_document_processor.ExtractionPersistenceService"
        ),
        patch(
            "app.processing.default_document_processor.ChunkPersistenceService"
        ),
        patch(
            "app.processing.default_document_processor.EmbeddingPersistenceService"
        ),
    ):
        result = processor.process(
            db=db,
            manual=manual,
        )

    assert result is None


def test_process_propagates_extraction_error(
    processor: ManualProcessingPipeline,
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
    processor: ManualProcessingPipeline,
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
    processor: ManualProcessingPipeline,
    extractor: Mock,
    embedding_engine: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result
    embedding_engine.embed.return_value = ()

    with (
        patch(
            "app.processing.default_document_processor.ExtractionPersistenceService"
        ) as extraction_cls,
        patch(
            "app.processing.default_document_processor.ChunkPersistenceService"
        ) as chunk_cls,
        patch(
            "app.processing.default_document_processor.EmbeddingPersistenceService"
        ) as embedding_cls,
    ):
        extraction_persistence = extraction_cls.return_value
        chunk_persistence = chunk_cls.return_value
        embedding_persistence = embedding_cls.return_value

        extracted_document = Mock()
        extraction_persistence.replace.return_value = extracted_document

        chunk_persistence.replace.return_value = []

        processor.process(
            db=db,
            manual=manual,
        )

    assert extractor.extract.call_count == 1
    assert extraction_persistence.replace.call_count == 1
    assert chunk_persistence.replace.call_count == 1
    assert embedding_engine.embed.call_count == 1
    assert embedding_persistence.replace.call_count == 1


def test_process_calls_chunker(
    processor: ManualProcessingPipeline,
    extractor: Mock,
    chunker: FakeChunker,
    embedding_engine: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result
    embedding_engine.embed.return_value = ()

    with (
        patch(
            "app.processing.default_document_processor.ExtractionPersistenceService"
        ),
        patch(
            "app.processing.default_document_processor.ChunkPersistenceService"
        ),
        patch(
            "app.processing.default_document_processor.EmbeddingPersistenceService"
        ),
    ):
        processor.process(
            db=db,
            manual=manual,
        )

    assert chunker.calls == [extraction_result]


def test_process_calls_embedding_engine(
    processor: ManualProcessingPipeline,
    extractor: Mock,
    chunker: FakeChunker,
    embedding_engine: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
) -> None:
    extractor.extract.return_value = extraction_result
    embedding_engine.embed.return_value = ()

    with (
        patch(
            "app.processing.default_document_processor.ExtractionPersistenceService"
        ) as extraction_cls,
        patch(
            "app.processing.default_document_processor.ChunkPersistenceService"
        ) as chunk_cls,
        patch(
            "app.processing.default_document_processor.EmbeddingPersistenceService"
        ),
    ):
        extracted_document = Mock()
        extraction_cls.return_value.replace.return_value = extracted_document

        stored_chunks = []
        chunk_cls.return_value.replace.return_value = stored_chunks

        processor.process(
            db=db,
            manual=manual,
        )

    embedding_engine.embed.assert_called_once_with(
        tuple(chunker.chunks),
    )


def test_process_propagates_chunking_error(
    extractor: Mock,
    db: Mock,
    manual: Manual,
    extraction_result: ExtractionResult,
    embedding_engine: Mock,
) -> None:
    extractor.extract.return_value = extraction_result

    chunker = FakeChunker(
        exception=RuntimeError("Chunking failed."),
    )

    processor = ManualProcessingPipeline(
        extractor=extractor,
        chunker=chunker,
        embedding_engine=embedding_engine,
    )

    with patch(
        "app.processing.default_document_processor.ExtractionPersistenceService"
    ):
        with pytest.raises(
            RuntimeError,
            match="Chunking failed.",
        ):
            processor.process(
                db=db,
                manual=manual,
            )