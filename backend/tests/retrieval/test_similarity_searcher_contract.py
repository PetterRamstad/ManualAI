import pytest
from app.processing.chunking import DocumentChunk
from app.processing.embedding import QueryEmbedding
from app.retrieval.similarity_search_result import SimilaritySearchResult
from tests.retrieval.fake_similarity_searcher import FakeSimilaritySearcher


def test_search_returns_results() -> None:
    chunk = DocumentChunk(
        chunk_id=0,
        text="Chunk",
        page_numbers=(1,),
        start_offset=0,
        end_offset=5,
    )

    result = SimilaritySearchResult(
        chunk=chunk,
        similarity_score=0.95,
    )

    searcher = FakeSimilaritySearcher(
        results=(result,),
    )

    embedding = QueryEmbedding(
        model_name="test-model",
        values=(1.0, 2.0),
    )

    assert searcher.search(embedding) == (result,)


def test_search_records_calls() -> None:
    searcher = FakeSimilaritySearcher()

    embedding = QueryEmbedding(
        model_name="test-model",
        values=(1.0,),
    )

    searcher.search(
        embedding,
        limit=5,
    )

    assert searcher.calls == [
        (embedding, 5),
    ]


def test_search_propagates_exception() -> None:
    searcher = FakeSimilaritySearcher(
        exception=RuntimeError("Search failed."),
    )

    embedding = QueryEmbedding(
        model_name="test-model",
        values=(1.0,),
    )

    with pytest.raises(RuntimeError, match="Search failed."):
        searcher.search(embedding)
