from app.generation import Prompt
from app.generation.language_model_response import (
    LanguageModelResponse,
)
from app.generation.providers.ollama import (
    OllamaConfiguration,
    OllamaLanguageModel,
)
from tests.generation.fakes.fake_ollama_client import (
    FakeOllamaClient,
)


def test_default_configuration() -> None:
    model = OllamaLanguageModel(
        client=FakeOllamaClient(),
    )

    assert model.configuration == OllamaConfiguration()


def test_custom_configuration() -> None:
    configuration = OllamaConfiguration(
        model_name="llama3.2",
        host="http://example.com",
        timeout=120.0,
    )

    model = OllamaLanguageModel(
        configuration=configuration,
        client=FakeOllamaClient(),
    )

    assert model.configuration is configuration


def test_generate_delegates_to_client() -> None:
    client = FakeOllamaClient()

    model = OllamaLanguageModel(
        client=client,
    )

    prompt = Prompt(
        system="System",
        user="User",
    )

    response = model.generate(
        prompt=prompt,
    )

    assert response == LanguageModelResponse(
        text="Generated response",
        model_name="llama3.1:8b",
    )

    assert client.calls == [prompt]
