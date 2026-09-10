from app.generation import GeneratedResponse
from tests.generation.fakes.fake_response_generator import (
    FakeResponseGenerator,
)


def test_generate_returns_generated_response() -> None:
    expected = GeneratedResponse(
        answer="Hello!",
        citations=(),
    )

    generator = FakeResponseGenerator(expected)

    response = generator.generate(
        query="Hi",
        retrieval_results=(),
    )

    assert response is expected
