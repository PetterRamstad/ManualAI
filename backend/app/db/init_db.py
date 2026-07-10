import app.models  # noqa: F401
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import engine


def init_db() -> None:
    settings = get_settings()

    settings.database_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    settings.upload_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    Base.metadata.create_all(bind=engine)