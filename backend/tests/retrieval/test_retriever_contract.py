from app.retrieval import RetrievalRequest, RetrievalResult, RetrieverConfiguration
from tests.factories import create_similarity_search_result
from tests.retrieval.fake_retriever import FakeRetriever


def test_configuration_is_exposed() -> None:
    retriever = FakeRetriever()
    assert retriever.configuration == RetrieverConfiguration()


def test_retrieve_returns_configured_chunks() -> None:
    result = create_similarity_search_result().to_retrieval_result(rank=1)
    retriever = FakeRetriever(returned_results=(result,))
    retrieved = retriever.retrieve(RetrievalRequest(query="manual"))
    assert retrieved == (result,)


def test_retrieve_returns_retrieval_results() -> None:
    result = create_similarity_search_result().to_retrieval_result(rank=1)
    retriever = FakeRetriever(returned_results=(result,))
    retrieved = retriever.retrieve(RetrievalRequest(query="manual"))
    assert all(isinstance(item, RetrievalResult) for item in retrieved)


def test_retrieve_records_calls() -> None:
    retriever = FakeRetriever()
    first = RetrievalRequest(query="printer")
    second = RetrievalRequest(query="scanner", top_k=5, candidate_k=5)
    retriever.retrieve(first)
    retriever.retrieve(second)
    assert [call.request for call in retriever.calls] == [first, second]


def test_retrieve_propagates_exception() -> None:
    retriever = FakeRetriever(exception=RuntimeError("Retrieval failed."))
    request = RetrievalRequest(query="manual")
    try:
        retriever.retrieve(request)
    except RuntimeError as exc:
        assert str(exc) == "Retrieval failed."
    else:
        raise AssertionError("Expected retrieval exception")
