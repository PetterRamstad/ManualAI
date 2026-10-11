import pytest

from app.retrieval import RetrievalRequest


def test_request_rejects_blank_query() -> None:
    with pytest.raises(ValueError):
        RetrievalRequest(query="   ")


def test_request_defaults_are_useful() -> None:
    request = RetrievalRequest(query="How do I reset it?")

    assert request.top_k == 5
    assert request.candidate_k == 30
    assert request.score_threshold == 0.0


def test_candidate_k_cannot_be_smaller_than_top_k() -> None:
    with pytest.raises(ValueError):
        RetrievalRequest(query="x", top_k=5, candidate_k=2)
