from app.processing.chunking import DocumentChunk
from app.processing.embedding import QueryEmbedding
from app.retrieval.configuration import RetrieverConfiguration
from app.retrieval.similarity_search_result import SimilaritySearchResult
from app.retrieval.simple_retriever import SimpleRetriever
from tests.retrieval.fake_query_embedding_engine import FakeQueryEmbeddingEngine
from tests.retrieval.fake_similarity_searcher import FakeSimilaritySearcher


def test_configuration_is_exposed() -> None:
    configuration = RetrieverConfiguration()

    retriever = SimpleRetriever(
        embedder=FakeQueryEmbeddingEngine(),
        searcher=FakeSimilaritySearcher(),
        configuration=configuration,
    )

    assert retriever.configuration is configuration


def test_retrieve_returns_search_results() -> None:
    chunk = DocumentChunk(
        chunk_id=0,
        text="Example chunk.",
        page_numbers=(1,),
        start_offset=0,
        end_offset=13,
    )

    result = SimilaritySearchResult(
        chunk=chunk,
        similarity_score=0.91,
    )

    searcher = FakeSimilaritySearcher(
        results=(result,),
    )

    retriever = SimpleRetriever(
        embedder=FakeQueryEmbeddingEngine(),
        searcher=searcher,
    )

    assert retriever.retrieve("printer") == (result,)


def test_retrieve_calls_dependencies() -> None:
    embedding = QueryEmbedding(
        model_name="fake-model",
        values=(0.1, 0.2),
    )

    embedder = FakeQueryEmbeddingEngine(
        embedding=embedding,
    )

    searcher = FakeSimilaritySearcher()

    retriever = SimpleRetriever(
        embedder=embedder,
        searcher=searcher,
    )

    retriever.retrieve(
        "printer",
        limit=3,
    )

    assert embedder.calls == [
        "printer",
    ]

    assert searcher.calls == [
        (embedding, 3),
    ]
