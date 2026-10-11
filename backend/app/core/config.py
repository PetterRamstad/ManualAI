from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ManualAI API"
    app_description: str = "Backend API for the ManualAI application."
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False
    log_level: str = "INFO"

    data_directory: Path = Path("data")
    database_directory: Path = Path("data/database")
    upload_directory: Path = Path("data/uploads")

    max_upload_size_mb: int = 50
    background_worker_count: int = 2

    database_url: str = "sqlite:///./data/database/manualai.db"

    # RAG / retrieval
    embedding_model_name: str = "intfloat/multilingual-e5-small"
    embedding_device: str = "cpu"
    embedding_batch_size: int = 32
    retrieval_default_limit: int = 10
    retrieval_candidate_limit: int = 30
    retrieval_score_threshold: float = 0.0
    retrieval_backend: str = "sqlite"
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "manualai"

    # Generation
    ollama_host: str = "http://localhost:11434"
    ollama_model_name: str = "llama3.1:8b"
    ollama_timeout: float = 60.0

    # Security / API
    api_key: str | None = None
    cors_origins: str = "http://localhost:3000,http://localhost:8000"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
