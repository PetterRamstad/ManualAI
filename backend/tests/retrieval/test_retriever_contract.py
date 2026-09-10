import pytest
from app.retrieval import (
    RetrieverConfiguration,
    SimilaritySearchResult,
)
from tests.factories import create_similarity_search_result
from tests.retrieval.fake_retriever import FakeRetriever


def test_configuration_is_exposed() -> None:
    retriever = FakeRetriever()

    assert retriever.configuration == RetrieverConfiguration()


def test_retrieve_returns_configured_chunks() -> None:
    retrieved_chunk = create_similarity_search_result()

    retriever = FakeRetriever(
        returned_results=(retrieved_chunk,),
    )

    result = retriever.retrieve("manual")

    assert result == (retrieved_chunk,)


def test_retrieve_returns_retrieved_chunks() -> None:
    retrieved_chunk = create_similarity_search_result()

    retriever = FakeRetriever(
        returned_results=(retrieved_chunk,),
    )

    result = retriever.retrieve("manual")

    assert all(isinstance(chunk, SimilaritySearchResult) for chunk in result)


def test_retrieve_records_calls() -> None:
    retriever = FakeRetriever()

    retriever.retrieve("printer")
    retriever.retrieve("scanner", limit=5)

    assert retriever.calls == [
        ("printer", 10),
        ("scanner", 5),
    ]


def test_retrieve_propagates_exception() -> None:
    retriever = FakeRetriever(
        exception=RuntimeError("Retrieval failed."),
    )

    with pytest.raises(RuntimeError, match="Retrieval failed."):
        retriever.retrieve("manual")
