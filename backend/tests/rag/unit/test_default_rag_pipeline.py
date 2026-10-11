import pytest
from app.generation import GeneratedResponse
from app.rag.configuration import RAGConfiguration
from app.rag.default_rag_pipeline import DefaultRAGPipeline
from app.rag.models import RAGRequest, RAGResponse
from app.retrieval import RetrievalRequest
from tests.generation.fakes.fake_response_generator import (
    FakeResponseGenerator,
)
from tests.retrieval.fake_retriever import FakeRetriever


def test_configuration_returns_configuration() -> None:
    configuration = RAGConfiguration()

    pipeline = DefaultRAGPipeline(
        retriever=FakeRetriever(),
        response_generator=FakeResponseGenerator(
            response=GeneratedResponse(
                answer="Answer",
                citations=(),
            ),
        ),
        configuration=configuration,
    )

    assert pipeline.configuration is configuration


def test_run_calls_retriever() -> None:
    pipeline = DefaultRAGPipeline(
        retriever=FakeRetriever(),
        response_generator=FakeResponseGenerator(
            response=GeneratedResponse(
                answer="Answer",
                citations=(),
            ),
        ),
    )

    request = RAGRequest(
        query="What is ManualAI?",
    )

    pipeline.run(request)

    assert len(pipeline._retriever.calls) == 1
    assert pipeline._retriever.calls[0].request == RetrievalRequest(
        query="What is ManualAI?",
        top_k=5,
        candidate_k=30,
        score_threshold=0.0,
    )


def test_run_calls_response_generator() -> None:
    retriever = FakeRetriever()

    response_generator = FakeResponseGenerator(
        response=GeneratedResponse(
            answer="Answer",
            citations=(),
        ),
    )

    pipeline = DefaultRAGPipeline(
        retriever=retriever,
        response_generator=response_generator,
    )

    request = RAGRequest(
        query="Question",
    )

    pipeline.run(request)

    assert response_generator.calls == [
        (
            "Question",
            (),
        ),
    ]


def test_run_returns_response() -> None:
    generated_response = GeneratedResponse(
        answer="Generated answer",
        citations=(),
    )

    pipeline = DefaultRAGPipeline(
        retriever=FakeRetriever(),
        response_generator=FakeResponseGenerator(
            response=generated_response,
        ),
    )

    response = pipeline.run(
        RAGRequest(
            query="Question",
        ),
    )

    assert response == RAGResponse(
        generated_response=generated_response,
    )


def test_run_propagates_retriever_exception() -> None:
    pipeline = DefaultRAGPipeline(
        retriever=FakeRetriever(
            exception=RuntimeError("Retriever failed"),
        ),
        response_generator=FakeResponseGenerator(
            response=GeneratedResponse(
                answer="Answer",
                citations=(),
            ),
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="Retriever failed",
    ):
        pipeline.run(
            RAGRequest(query="Question"),
        )


def test_run_propagates_response_generator_exception() -> None:
    pipeline = DefaultRAGPipeline(
        retriever=FakeRetriever(),
        response_generator=FakeResponseGenerator(
            response=GeneratedResponse(
                answer="Answer",
                citations=(),
            ),
            exception=RuntimeError("Generation failed"),
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="Generation failed",
    ):
        pipeline.run(
            RAGRequest(query="Question"),
        )


def test_run_raises_candidate_limit_to_match_explicit_top_k() -> None:
    retriever = FakeRetriever()
    pipeline = DefaultRAGPipeline(
        retriever=retriever,
        response_generator=FakeResponseGenerator(
            response=GeneratedResponse(answer="Answer", citations=()),
        ),
        configuration=RAGConfiguration(
            default_top_k=5,
            default_candidate_k=30,
        ),
    )

    pipeline.run(RAGRequest(query="Question", top_k=50))

    assert retriever.calls[0].request == RetrievalRequest(
        query="Question",
        top_k=50,
        candidate_k=50,
        score_threshold=0.0,
    )
