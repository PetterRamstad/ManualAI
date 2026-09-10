from app.processing.chunking import DocumentChunk
from tests.processing.embedding.fake_embedding_engine import FakeEmbeddingEngine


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
