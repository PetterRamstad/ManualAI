import pytest
from pydantic import ValidationError

from app.schemas.rag_request import RAGRequestBody


def test_rag_request_accepts_valid_candidate_limits() -> None:
    request = RAGRequestBody(query="How do I reset it?", top_k=5, candidate_k=10)

    assert request.top_k == 5
    assert request.candidate_k == 10


def test_rag_request_rejects_candidate_limit_below_top_k() -> None:
    with pytest.raises(ValidationError, match="candidate_k must be greater than or equal to top_k"):
        RAGRequestBody(query="Question", top_k=10, candidate_k=5)


def test_rag_request_allows_defaults_to_be_resolved_by_runtime() -> None:
    request = RAGRequestBody(query="Question", top_k=5)

    assert request.top_k == 5
    assert request.candidate_k is None
