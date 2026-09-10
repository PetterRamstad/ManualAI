from app.rag.runtime import RAGRuntime
from tests.factories import create_generated_response
from tests.generation.fakes.fake_response_generator import (
    FakeResponseGenerator,
)
from tests.retrieval.fake_query_embedding_engine import FakeQueryEmbeddingEngine


def test_properties_return_dependencies() -> None:
    embedding_engine = FakeQueryEmbeddingEngine()

    response_generator = FakeResponseGenerator(
        response=create_generated_response(),
    )

    runtime = RAGRuntime(
        embedding_engine=embedding_engine,
        response_generator=response_generator,
    )

    assert runtime.embedding_engine is embedding_engine
    assert runtime.response_generator is response_generator