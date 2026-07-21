from app.processing.chunking import DocumentChunk
from app.extraction.models import (
    ExtractionPage,
    ExtractionResult,
)

from tests.processing.chunking.fake_chunker import FakeChunker


def create_extraction_result() -> ExtractionResult:
    return ExtractionResult(
        pages=(
            ExtractionPage(
                page_number=1,
                text="Hello World",
            ),
        )
    )


def test_chunk_returns_tuple() -> None:
    chunker = FakeChunker()

    result = chunker.chunk(create_extraction_result())

    assert isinstance(result, tuple)


def test_chunk_returns_document_chunks() -> None:
    expected = (
        DocumentChunk(
            chunk_id=0,
            text="Hello",
            page_numbers=(1,),
            start_offset=0,
            end_offset=5,
        ),
    )

    chunker = FakeChunker(chunks=expected)

    result = chunker.chunk(create_extraction_result())

    assert result == expected


def test_chunk_returns_empty_tuple() -> None:
    chunker = FakeChunker()

    result = chunker.chunk(create_extraction_result())

    assert result == ()


def test_configuration_property_returns_configuration() -> None:
    chunker = FakeChunker()

    assert chunker.configuration.chunk_size == 1000
    assert chunker.configuration.overlap == 100


def test_chunk_propagates_exception() -> None:
    chunker = FakeChunker(
        exception=RuntimeError("Boom"),
    )

    try:
        chunker.chunk(create_extraction_result())
        assert False
    except RuntimeError:
        pass