import app.models  # noqa: F401
from app.core.config import get_settings

settings = get_settings()


def init_db() -> None:
    settings.database_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    settings.upload_directory.mkdir(
        parents=True,
        exist_ok=True,
    )
