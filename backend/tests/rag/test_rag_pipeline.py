from app.rag.default_rag_pipeline import DefaultRAGPipeline
from app.retrieval import RetrievalRequest
from tests.factories import (
    create_generated_response,
    create_rag_request,
    create_similarity_search_result,
)
from tests.generation.fakes.fake_response_generator import (
    FakeResponseGenerator,
)
from tests.retrieval.fake_retriever import FakeRetriever


def test_pipeline_returns_generated_response() -> None:
    retrieval_results = (create_similarity_search_result(),)

    expected = create_generated_response(
        citations=retrieval_results,
    )

    pipeline = DefaultRAGPipeline(
        retriever=FakeRetriever(
            returned_results=retrieval_results,
        ),
        response_generator=FakeResponseGenerator(
            response=expected,
        ),
    )

    response = pipeline.run(
        create_rag_request(),
    )

    assert response.generated_response == expected


def test_pipeline_passes_retrieval_results_to_response_generator() -> None:
    retrieval_results = (create_similarity_search_result(),)

    response_generator = FakeResponseGenerator(
        response=create_generated_response(),
    )

    pipeline = DefaultRAGPipeline(
        retriever=FakeRetriever(
            returned_results=retrieval_results,
        ),
        response_generator=response_generator,
    )

    request = create_rag_request(
        query="Where is the manual?",
    )

    pipeline.run(request)

    assert response_generator.calls == [
        (
            "Where is the manual?",
            retrieval_results,
        ),
    ]


def test_pipeline_passes_query_to_retriever() -> None:
    retriever = FakeRetriever()

    pipeline = DefaultRAGPipeline(
        retriever=retriever,
        response_generator=FakeResponseGenerator(
            response=create_generated_response(),
        ),
    )

    pipeline.run(
        create_rag_request(
            query="My query",
        ),
    )

    assert len(retriever.calls) == 1
    assert retriever.calls[0].request == RetrievalRequest(
        query="My query",
        top_k=5,
        candidate_k=30,
        score_threshold=0.0,
    )
