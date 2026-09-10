from app.generation import GeneratedResponse
from app.generation.default_response_generator import DefaultResponseGenerator
from app.generation.language_model_response import LanguageModelResponse
from tests.factories import create_prompt, create_similarity_search_result
from tests.generation.fakes.fake_language_model import (
    FakeLanguageModel,
)
from tests.generation.fakes.fake_prompt_builder import (
    FakePromptBuilder,
)


def test_prompt_builder_property() -> None:
    builder = FakePromptBuilder()

    generator = DefaultResponseGenerator(
        prompt_builder=builder,
        language_model=FakeLanguageModel(),
    )

    assert generator.prompt_builder is builder


def test_language_model_property() -> None:
    model = FakeLanguageModel()

    generator = DefaultResponseGenerator(
        prompt_builder=FakePromptBuilder(),
        language_model=model,
    )

    assert generator.language_model is model


def test_generate_calls_prompt_builder() -> None:
    builder = FakePromptBuilder()

    generator = DefaultResponseGenerator(
        prompt_builder=builder,
        language_model=FakeLanguageModel(),
    )

    retrieval_results = (create_similarity_search_result("Step one."),)

    generator.generate(
        query="Reset printer",
        retrieval_results=retrieval_results,
    )

    assert builder.calls == [
        (
            "Reset printer",
            retrieval_results,
        )
    ]


def test_generate_calls_language_model() -> None:
    prompt = create_prompt(
        system="System",
        user="Prompt",
    )

    builder = FakePromptBuilder(
        prompt=prompt,
    )

    model = FakeLanguageModel()

    generator = DefaultResponseGenerator(
        prompt_builder=builder,
        language_model=model,
    )

    generator.generate(
        query="Question",
        retrieval_results=(),
    )

    assert model.calls == [prompt]


def test_generate_returns_generated_response() -> None:
    builder = FakePromptBuilder()

    model = FakeLanguageModel(
        response=LanguageModelResponse(
            text="Generated answer",
            model_name="llama3.1:8b",
        )
    )

    generator = DefaultResponseGenerator(
        prompt_builder=builder,
        language_model=model,
    )

    retrieval_results = (create_similarity_search_result("Chunk"),)

    response = generator.generate(
        query="Question",
        retrieval_results=retrieval_results,
    )

    assert response == GeneratedResponse(
        answer="Generated answer",
        citations=retrieval_results,
    )


def test_generate_handles_empty_results() -> None:
    generator = DefaultResponseGenerator(
        prompt_builder=FakePromptBuilder(),
        language_model=FakeLanguageModel(),
    )

    response = generator.generate(
        query="Unknown",
        retrieval_results=(),
    )

    assert response == GeneratedResponse(
        answer="Fake response",
        citations=(),
    )
