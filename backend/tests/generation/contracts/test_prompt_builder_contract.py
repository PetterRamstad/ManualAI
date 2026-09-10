from app.generation import Prompt
from tests.generation.fakes.fake_prompt_builder import FakePromptBuilder


def test_build_returns_prompt() -> None:
    builder = FakePromptBuilder()

    prompt = builder.build(
        query="Question",
        retrieval_results=(),
    )

    assert isinstance(prompt, Prompt)
