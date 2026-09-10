import pytest
from app.processing.chunking import DocumentChunk
from app.processing.embedding import (
    DocumentEmbedding,
    EmbeddingGenerationError,
    SentenceTransformerConfiguration,
)
from fake_embedding_engine import FakeEmbeddingEngine


def create_chunk(
    chunk_id: int = 1,
    text: str = "Chunk",
) -> DocumentChunk:
    return DocumentChunk(
        chunk_id=chunk_id,
        text=text,
        page_numbers=(1,),
        start_offset=0,
        end_offset=len(text),
    )


def create_embedding(
    chunk: DocumentChunk,
) -> DocumentEmbedding:
    return DocumentEmbedding(
        chunk_id=chunk.chunk_id,
        model_name="test-model",
        values=(0.1, 0.2, 0.3),
    )


def test_returns_tuple() -> None:
    chunk = create_chunk()

    engine = FakeEmbeddingEngine(
        embeddings=(create_embedding(chunk),),
    )

    result = engine.embed((chunk,))

    assert isinstance(result, tuple)


def test_returns_embedding_objects() -> None:
    chunk = create_chunk()

    engine = FakeEmbeddingEngine(
        embeddings=(create_embedding(chunk),),
    )

    result = engine.embed((chunk,))

    assert all(isinstance(item, DocumentEmbedding) for item in result)


def test_preserves_embedding_order() -> None:
    chunk1 = create_chunk(text="One")
    chunk2 = create_chunk(text="Two")
    chunk3 = create_chunk(text="Three")

    expected = (
        create_embedding(chunk1),
        create_embedding(chunk2),
        create_embedding(chunk3),
    )

    engine = FakeEmbeddingEngine(
        embeddings=expected,
    )

    result = engine.embed(
        (
            chunk1,
            chunk2,
            chunk3,
        )
    )

    assert result == expected


def test_returns_configuration() -> None:
    configuration = SentenceTransformerConfiguration(
        model_name="custom-model",
    )

    engine = FakeEmbeddingEngine(
        configuration=configuration,
    )

    assert engine.configuration == configuration


def test_propagates_exceptions() -> None:
    engine = FakeEmbeddingEngine(
        exception=EmbeddingGenerationError(),
    )

    with pytest.raises(EmbeddingGenerationError):
        engine.embed((create_chunk(),))


def test_records_calls() -> None:
    chunk = create_chunk()

    engine = FakeEmbeddingEngine()

    engine.embed((chunk,))

    assert engine.call_count == 1

    assert engine.calls == [
        (chunk,),
    ]


def test_multiple_calls_are_recorded() -> None:
    chunk1 = create_chunk(text="One")
    chunk2 = create_chunk(text="Two")
    chunk3 = create_chunk(text="Three")

    engine = FakeEmbeddingEngine()

    engine.embed((chunk1,))
    engine.embed((chunk2,))
    engine.embed((chunk3,))

    assert engine.call_count == 3

    assert engine.calls == [
        (chunk1,),
        (chunk2,),
        (chunk3,),
    ]
