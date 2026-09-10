from collections.abc import Generator
from pathlib import Path

import pytest
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import get_db
from app.extraction.pdfplumber_extractor import PdfPlumberExtractor
from app.main import create_app
from app.processing.default_document_processor import (
    ManualProcessingPipeline,
)
from app.processing.orchestrator import ProcessingOrchestrator
from app.processing.recovery import ProcessingRecoveryService
from app.processing.runtime import ProcessingRuntime
from app.rag.runtime import RAGRuntime
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from tests.factories import create_rag_response
from tests.helpers.background import FakeBackgroundTaskRunner
from tests.processing.chunking.fake_chunker import FakeChunker
from tests.processing.embedding.fake_embedding_engine import FakeEmbeddingEngine
from tests.rag.fakes.fake_rag_pipeline import FakeRAGPipeline
from tests.rag.fakes.fake_rag_runtime import FakeRAGRuntime


@pytest.fixture
def test_rag_runtime() -> FakeRAGRuntime:
    return FakeRAGRuntime(
        pipeline=FakeRAGPipeline(
            response=create_rag_response(),
        ),
    )

@pytest.fixture
def test_processing_recovery_service(
    testing_session_local: sessionmaker[Session],
    test_processing_runtime: ProcessingRuntime,
) -> ProcessingRecoveryService:
    return ProcessingRecoveryService(
        session_factory=testing_session_local,
        processing_runtime=test_processing_runtime,
    )


@pytest.fixture
def test_upload_directory(tmp_path: Path) -> Path:
    upload_directory = tmp_path / "uploads"
    upload_directory.mkdir()

    return upload_directory


@pytest.fixture
def testing_session_local(
    tmp_path: Path,
) -> Generator[sessionmaker[Session], None, None]:
    database_path = tmp_path / "test.db"

    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def enable_sqlite_foreign_keys(
        dbapi_connection,
        _connection_record,
    ) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    test_session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    Base.metadata.create_all(bind=engine)

    yield test_session_factory

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session(
    testing_session_local: sessionmaker[Session],
) -> Generator[Session, None, None]:
    with testing_session_local() as session:
        yield session


@pytest.fixture
def fake_task_runner() -> FakeBackgroundTaskRunner:
    return FakeBackgroundTaskRunner()


@pytest.fixture
def test_processing_runtime(
    testing_session_local: sessionmaker[Session],
    fake_task_runner: FakeBackgroundTaskRunner,
) -> ProcessingRuntime:
    document_processor = ManualProcessingPipeline(
        extractor=PdfPlumberExtractor(),
        chunker=FakeChunker(),
        embedding_engine=FakeEmbeddingEngine(),
    )

    processing_orchestrator = ProcessingOrchestrator(
        session_factory=testing_session_local,
        document_processor=document_processor,
    )

    return ProcessingRuntime(
        task_runner=fake_task_runner,
        orchestrator=processing_orchestrator,
    )


@pytest.fixture
def client(
    db_session: Session,
    test_upload_directory: Path,
    test_processing_runtime: ProcessingRuntime,
    test_processing_recovery_service: ProcessingRecoveryService,
    test_rag_runtime: RAGRuntime,
) -> Generator[TestClient, None, None]:
    settings = get_settings()

    original_upload_directory = settings.upload_directory
    settings.upload_directory = test_upload_directory

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    test_app = create_app(
        initialize_database=lambda: None,
        processing_runtime=test_processing_runtime,
        rag_runtime=test_rag_runtime,
        processing_recovery_service=test_processing_recovery_service,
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
