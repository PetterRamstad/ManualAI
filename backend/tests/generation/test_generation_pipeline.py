from app.generation import (
    GeneratedResponse,
    Prompt,
)
from app.generation.builders.default_prompt_builder import DefaultPromptBuilder
from app.generation.default_response_generator import DefaultResponseGenerator
from app.generation.language_model_response import LanguageModelResponse
from app.processing.chunking import DocumentChunk
from app.retrieval import SimilaritySearchResult
from tests.generation.fakes.fake_language_model import (
    FakeLanguageModel,
)


def create_result(
    text: str,
    score: float = 1.0,
) -> SimilaritySearchResult:
    return SimilaritySearchResult(
        chunk=DocumentChunk(
            chunk_id=0,
            text=text,
            page_numbers=(1,),
            start_offset=0,
            end_offset=len(text),
        ),
        similarity_score=score,
    )


def test_generation_pipeline_returns_generated_response() -> None:
    prompt_builder = DefaultPromptBuilder()

    language_model = FakeLanguageModel(
        response=LanguageModelResponse(
            text="Reset the printer by holding the reset button.",
            model_name="fake-model",
        )
    )

    generator = DefaultResponseGenerator(
        prompt_builder=prompt_builder,
        language_model=language_model,
    )

    retrieval_results = (
        create_result("Press and hold the reset button for five seconds."),
    )

    response = generator.generate(
        query="How do I reset the printer?",
        retrieval_results=retrieval_results,
    )

    assert response == GeneratedResponse(
        answer="Reset the printer by holding the reset button.",
        citations=retrieval_results,
    )


def test_generation_pipeline_passes_prompt_to_language_model() -> None:
    prompt_builder = DefaultPromptBuilder()

    language_model = FakeLanguageModel()

    generator = DefaultResponseGenerator(
        prompt_builder=prompt_builder,
        language_model=language_model,
    )

    retrieval_results = (create_result("Step one."),)

    generator.generate(
        query="Install",
        retrieval_results=retrieval_results,
    )

    assert len(language_model.calls) == 1

    prompt = language_model.calls[0]

    assert isinstance(prompt, Prompt)
    assert "Step one." in prompt.user
    assert "Install" in prompt.user


def test_generation_pipeline_handles_empty_retrieval_results() -> None:
    prompt_builder = DefaultPromptBuilder()

    language_model = FakeLanguageModel()

    generator = DefaultResponseGenerator(
        prompt_builder=prompt_builder,
        language_model=language_model,
    )

    response = generator.generate(
        query="Unknown question",
        retrieval_results=(),
    )

    assert response.answer == "Fake response"
    assert response.citations == ()
