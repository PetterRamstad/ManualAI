from app.generation import Prompt
from app.generation.language_model_response import LanguageModelResponse
from tests.generation.fakes.fake_language_model import FakeLanguageModel


def test_generate_returns_text() -> None:
    model = FakeLanguageModel()

    prompt = Prompt(
        system="System",
        user="Hello",
    )

    response = model.generate(prompt=prompt)

    assert isinstance(
        response,
        LanguageModelResponse,
    )
