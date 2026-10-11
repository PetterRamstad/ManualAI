from app.core.config import Settings
from app.generation.providers.ollama import OllamaConfiguration
from app.main import create_rag_runtime
from app.processing.embedding import SentenceTransformerConfiguration


def test_rag_runtime_uses_configured_model_settings(monkeypatch) -> None:
    from app import main

    settings = Settings(
        embedding_model_name="intfloat/multilingual-e5-small",
        embedding_device="cpu",
        embedding_batch_size=7,
        ollama_host="http://ollama.test:11434",
        ollama_model_name="llama3.1:8b",
        ollama_timeout=17,
        retrieval_backend="sqlite",
    )
    monkeypatch.setattr(main, "settings", settings)

    runtime = create_rag_runtime()

    assert runtime.embedding_engine.configuration == SentenceTransformerConfiguration(
        model_name=settings.embedding_model_name,
        device=settings.embedding_device,
        batch_size=settings.embedding_batch_size,
    )
    assert runtime.response_generator.language_model.configuration == OllamaConfiguration(
        host=settings.ollama_host,
        model_name=settings.ollama_model_name,
        timeout=settings.ollama_timeout,
    )
