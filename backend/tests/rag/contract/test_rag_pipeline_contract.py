import pytest
from app.rag.configuration import RAGConfiguration
from app.rag.models import RAGRequest, RAGResponse
from tests.rag.fakes.fake_rag_pipeline import FakeRAGPipeline
from app.generation.generated_response import GeneratedResponse


def test_configuration_returns_configuration() -> None:
    configuration = RAGConfiguration()

    pipeline = FakeRAGPipeline(
        configuration=configuration,
        response=RAGResponse(
            generated_response=GeneratedResponse(
                answer="Hello",
                citations=(),
            ),
        ),
    )

    assert pipeline.configuration is configuration


def test_run_returns_response() -> None:
    request = RAGRequest(query="What is ManualAI?")

    expected = RAGResponse(
        generated_response=GeneratedResponse(
            answer="ManualAI is ...",
            citations=(),
        ),
    )

    pipeline = FakeRAGPipeline(response=expected)

    response = pipeline.run(request)

    assert response == expected


def test_run_records_request() -> None:
    request = RAGRequest(query="Question")

    pipeline = FakeRAGPipeline(
        response=RAGResponse(
            generated_response=GeneratedResponse(
                answer="Answer",
                citations=(),
            ),
        ),
    )

    pipeline.run(request)

    assert pipeline.requests == [request]


def test_run_raises_configured_exception() -> None:
    pipeline = FakeRAGPipeline(
        exception=RuntimeError("boom"),
    )

    with pytest.raises(RuntimeError, match="boom"):
        pipeline.run(RAGRequest(query="Question"))
