from collections.abc import Generator
from pathlib import Path

import pytest
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import get_db
from app.main import create_app
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


@pytest.fixture
def test_upload_directory(tmp_path: Path) -> Path:
    upload_directory = tmp_path / "uploads"
    upload_directory.mkdir()

    return upload_directory


@pytest.fixture
def db_session(tmp_path: Path) -> Generator[Session, None, None]:
    database_path = tmp_path / "test.db"

    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )

    testing_session_local = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    Base.metadata.create_all(bind=engine)

    with testing_session_local() as session:
        yield session

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def client(
    db_session: Session,
    test_upload_directory: Path,
) -> Generator[TestClient, None, None]:
    settings = get_settings()

    original_upload_directory = settings.upload_directory
    settings.upload_directory = test_upload_directory

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    test_app = create_app(
        initialize_database=lambda: None,
    )

    test_app.dependency_overrides[get_db] = override_get_db

    with TestClient(test_app) as test_client:
        yield test_client

    test_app.dependency_overrides.clear()
    settings.upload_directory = original_upload_directory

@pytest.fixture
def small_upload_limit() -> Generator[None, None, None]:
    settings = get_settings()

    original_max_upload_size_mb = settings.max_upload_size_mb
    settings.max_upload_size_mb = 1

    yield

    settings.max_upload_size_mb = original_max_upload_size_mb