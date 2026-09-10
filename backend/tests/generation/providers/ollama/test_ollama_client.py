from unittest.mock import Mock

import httpx
import pytest
from app.generation import Prompt
from app.generation.language_model_response import (
    LanguageModelResponse,
)
from app.generation.providers.ollama.client import (
    OllamaClient,
)
from app.generation.providers.ollama.configuration import (
    OllamaConfiguration,
)


def test_default_configuration() -> None:
    configuration = OllamaConfiguration()

    client = OllamaClient(configuration)

    assert client.configuration == configuration


def test_custom_http_client() -> None:
    configuration = OllamaConfiguration()

    http_client = Mock(spec=httpx.Client)

    client = OllamaClient(
        configuration=configuration,
        http_client=http_client,
    )

    assert client.configuration == configuration


def test_generate_returns_language_model_response() -> None:
    http_client = Mock(spec=httpx.Client)

    response = Mock()
    response.json.return_value = {
        "response": "Generated answer",
        "model": "llama3.1:8b",
    }
    response.raise_for_status.return_value = None

    http_client.post.return_value = response

    configuration = OllamaConfiguration()

    client = OllamaClient(
        configuration=configuration,
        http_client=http_client,
    )

    result = client.generate(
        prompt=Prompt(
            system="System",
            user="User",
        ),
    )

    assert result == LanguageModelResponse(
        text="Generated answer",
        model_name="llama3.1:8b",
    )


def test_generate_posts_expected_payload() -> None:
    http_client = Mock(spec=httpx.Client)

    response = Mock()
    response.json.return_value = {
        "response": "Generated answer",
        "model": "llama3.1:8b",
    }
    response.raise_for_status.return_value = None

    http_client.post.return_value = response

    configuration = OllamaConfiguration(
        model_name="llama3.1:8b",
    )

    client = OllamaClient(
        configuration=configuration,
        http_client=http_client,
    )

    prompt = Prompt(
        system="System prompt",
        user="User prompt",
    )

    client.generate(
        prompt=prompt,
    )

    http_client.post.assert_called_once_with(
        "/api/generate",
        json={
            "model": "llama3.1:8b",
            "system": "System prompt",
            "prompt": "User prompt",
            "stream": False,
        },
    )


def test_generate_propagates_http_errors() -> None:
    http_client = Mock(spec=httpx.Client)

    http_client.post.side_effect = httpx.HTTPError("Connection failed")

    client = OllamaClient(
        configuration=OllamaConfiguration(),
        http_client=http_client,
    )

    with pytest.raises(httpx.HTTPError):
        client.generate(
            prompt=Prompt(
                system=None,
                user="Hello",
            ),
        )
