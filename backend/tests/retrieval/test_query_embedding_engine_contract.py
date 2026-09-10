import pytest
from app.processing.embedding import (
    QueryEmbedding,
    SentenceTransformerConfiguration,
)
from tests.retrieval.fake_query_embedding_engine import (
    FakeQueryEmbeddingEngine,
)


def test_configuration_is_exposed() -> None:
    engine = FakeQueryEmbeddingEngine()

    assert engine.configuration == SentenceTransformerConfiguration()


def test_embed_returns_embedding() -> None:
    embedding = QueryEmbedding(
        model_name="test-model",
        values=(1.0, 2.0),
    )

    engine = FakeQueryEmbeddingEngine(
        embedding=embedding,
    )

    assert engine.embed("manual") == embedding


def test_embed_records_calls() -> None:
    engine = FakeQueryEmbeddingEngine()

    engine.embed("printer")

    assert engine.calls == [
        "printer",
    ]


def test_embed_propagates_exception() -> None:
    engine = FakeQueryEmbeddingEngine(
        exception=RuntimeError("Embedding failed."),
    )

    with pytest.raises(RuntimeError, match="Embedding failed."):
        engine.embed("printer")
