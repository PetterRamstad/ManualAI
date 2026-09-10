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

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
