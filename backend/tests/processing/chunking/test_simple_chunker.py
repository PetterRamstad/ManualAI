from dataclasses import FrozenInstanceError

import pytest

from app.processing.chunking import (
    DocumentChunk,
    SimpleChunker,
    SimpleChunkerConfiguration,
)
from app.extraction import (
    ExtractionPage,
    ExtractionResult,
)


def create_extraction_result(
    *pages: tuple[int, str],
) -> ExtractionResult:
    return ExtractionResult(
        pages=tuple(
            ExtractionPage(
                page_number=page_number,
                text=text,
            )
            for page_number, text in pages
        )
    )


def create_text(length: int) -> str:
    return "".join(
        chr(ord("A") + (i % 26))
        for i in range(length)
    )


# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------


def test_default_configuration() -> None:
    chunker = SimpleChunker()

    assert chunker.configuration.chunk_size == 1000
    assert chunker.configuration.overlap == 100


def test_custom_configuration() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=500,
        overlap=50,
    )

    chunker = SimpleChunker(configuration)

    assert chunker.configuration is configuration


def test_configuration_is_immutable() -> None:
    configuration = SimpleChunkerConfiguration()

    with pytest.raises(FrozenInstanceError):
        configuration.chunk_size = 2000


# ------------------------------------------------------------------
# Empty extraction
# ------------------------------------------------------------------


def test_empty_extraction_returns_no_chunks() -> None:
    chunker = SimpleChunker()

    extraction = ExtractionResult(
        pages=(),
    )

    result = chunker.chunk(extraction)

    assert result == ()


# ------------------------------------------------------------------
# Single chunk
# ------------------------------------------------------------------


def test_single_page_creates_single_chunk() -> None:
    chunker = SimpleChunker()

    extraction = create_extraction_result(
        (1, "Hello World"),
    )

    result = chunker.chunk(extraction)

    assert len(result) == 1


def test_chunk_contains_original_text() -> None:
    text = "Hello World"

    chunker = SimpleChunker()

    extraction = create_extraction_result(
        (1, text),
    )

    result = chunker.chunk(extraction)

    assert result[0].text == text


def test_chunk_id_starts_at_zero() -> None:
    chunker = SimpleChunker()

    extraction = create_extraction_result(
        (1, "Hello"),
    )

    result = chunker.chunk(extraction)

    assert result[0].chunk_id == 0


def test_chunk_has_correct_offsets() -> None:
    chunker = SimpleChunker()

    extraction = create_extraction_result(
        (1, "Hello World"),
    )

    result = chunker.chunk(extraction)

    assert result[0].start_offset == 0
    assert result[0].end_offset == len("Hello World")


def test_chunk_has_correct_page_numbers() -> None:
    chunker = SimpleChunker()

    extraction = create_extraction_result(
        (1, "Hello World"),
    )

    result = chunker.chunk(extraction)

    assert result[0].page_numbers == (1,)


# ------------------------------------------------------------------
# Multiple chunks
# ------------------------------------------------------------------


def test_multiple_chunks_are_created() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=10,
        overlap=0,
    )

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, create_text(25)),
    )

    result = chunker.chunk(extraction)

    assert len(result) == 3


def test_chunk_ids_are_sequential() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=10,
        overlap=0,
    )

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, create_text(25)),
    )

    result = chunker.chunk(extraction)

    assert [chunk.chunk_id for chunk in result] == [
        0,
        1,
        2,
    ]


def test_last_chunk_can_be_smaller() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=10,
        overlap=0,
    )

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, create_text(25)),
    )

    result = chunker.chunk(extraction)

    assert len(result[-1].text) == 5


def test_chunk_exactly_equal_to_chunk_size() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=10,
        overlap=0,
    )

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, create_text(10)),
    )

    result = chunker.chunk(extraction)

    assert len(result) == 1


# ------------------------------------------------------------------
# Multiple pages
# ------------------------------------------------------------------


def test_chunk_spanning_multiple_pages() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=20,
        overlap=0,
    )

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, "Hello "),
        (2, "World"),
    )

    result = chunker.chunk(extraction)

    assert result[0].page_numbers == (1, 2)


def test_chunks_from_multiple_pages() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=10,
        overlap=0,
    )

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, create_text(10)),
        (2, create_text(10)),
        (3, create_text(10)),
    )

    result = chunker.chunk(extraction)

    assert len(result) == 3


# ------------------------------------------------------------------
# Overlap
# ------------------------------------------------------------------


def test_chunks_overlap_by_configuration_amount() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=10,
        overlap=2,
    )

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, create_text(25)),
    )

    result = chunker.chunk(extraction)

    assert result[0].text[-2:] == result[1].text[:2]


# ------------------------------------------------------------------
# Validation
# ------------------------------------------------------------------


def test_chunk_size_must_be_positive() -> None:
    with pytest.raises(ValueError):
        SimpleChunkerConfiguration(
            chunk_size=0,
        )


def test_overlap_cannot_be_negative() -> None:
    with pytest.raises(ValueError):
        SimpleChunkerConfiguration(
            overlap=-1,
        )


def test_overlap_must_be_smaller_than_chunk_size() -> None:
    with pytest.raises(ValueError):
        SimpleChunkerConfiguration(
            chunk_size=100,
            overlap=100,
        )


# ------------------------------------------------------------------
# Algorithm invariants
# ------------------------------------------------------------------


def test_every_character_is_present() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=10,
        overlap=0,
    )

    original = create_text(100)

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, original),
    )

    result = chunker.chunk(extraction)

    reconstructed = "".join(
        chunk.text
        for chunk in result
    )

    assert reconstructed == original


def test_chunks_are_returned_in_order() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=10,
        overlap=0,
    )

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, create_text(50)),
    )

    result = chunker.chunk(extraction)

    offsets = [
        chunk.start_offset
        for chunk in result
    ]

    assert offsets == sorted(offsets)


def test_offsets_are_monotonic() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=10,
        overlap=0,
    )

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, create_text(50)),
    )

    result = chunker.chunk(extraction)

    for previous, current in zip(result, result[1:]):
        assert current.start_offset >= previous.start_offset
        assert current.end_offset >= previous.end_offset

def test_chunk_page_numbers_include_all_pages() -> None:
    configuration = SimpleChunkerConfiguration(
        chunk_size=100,
        overlap=0,
    )

    chunker = SimpleChunker(configuration)

    extraction = create_extraction_result(
        (1, "A"),
        (2, "B"),
        (3, "C"),
    )

    result = chunker.chunk(extraction)

    assert result[0].page_numbers == (1, 2, 3)