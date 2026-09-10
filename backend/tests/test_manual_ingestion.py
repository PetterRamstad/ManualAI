from io import BytesIO
from pathlib import Path

import app.services.manual_ingestion_service as ingestion_service
import pytest
from app.extraction.pdfplumber_extractor import PdfPlumberExtractor
from app.models.manual import Manual
from app.models.processing_job import (
    ProcessingJob,
    ProcessingStatus,
)
from app.processing.default_document_processor import (
    ManualProcessingPipeline,
)
from app.processing.orchestrator import ProcessingOrchestrator
from app.processing.runtime import ProcessingRuntime
from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker
from starlette.datastructures import Headers
from tests.helpers.background import FakeBackgroundTaskRunner
from tests.processing.chunking.fake_chunker import FakeChunker
from tests.processing.embedding.fake_embedding_engine import FakeEmbeddingEngine


def create_processing_runtime(
    testing_session_local: sessionmaker[Session],
    task_runner: FakeBackgroundTaskRunner,
) -> ProcessingRuntime:
    document_processor = ManualProcessingPipeline(
        extractor=PdfPlumberExtractor(),
        chunker=FakeChunker(),
        embedding_engine=FakeEmbeddingEngine(),
    )

    orchestrator = ProcessingOrchestrator(
        session_factory=testing_session_local,
        document_processor=document_processor,
    )

    return ProcessingRuntime(
        task_runner=task_runner,
        orchestrator=orchestrator,
    )


def create_test_upload_file() -> UploadFile:
    return UploadFile(
        filename="test-manual.pdf",
        file=BytesIO(b"%PDF-1.7 test content"),
        headers=Headers(
            {
                "content-type": "application/pdf",
            }
        ),
    )


def test_ingest_manual_creates_manual_and_processing_job(
    db_session: Session,
    testing_session_local: sessionmaker[Session],
    test_upload_directory: Path,
) -> None:
    task_runner = FakeBackgroundTaskRunner()

    processing_runtime = create_processing_runtime(
        testing_session_local=testing_session_local,
        task_runner=task_runner,
    )

    file = create_test_upload_file()

    manual = ingestion_service.ingest_manual(
        db=db_session,
        file=file,
        title="Test Manual",
        upload_directory=test_upload_directory,
        max_upload_size=10 * 1024 * 1024,
        processing_runtime=processing_runtime,
    )

    stored_manual = db_session.get(
        Manual,
        manual.id,
    )

    processing_job = db_session.scalar(
        select(ProcessingJob).where(ProcessingJob.manual_id == manual.id)
    )

    assert stored_manual is not None
    assert processing_job is not None
    assert processing_job.status == ProcessingStatus.PENDING
    assert len(task_runner.tasks) == 1


def test_ingest_manual_rolls_back_and_deletes_file_on_failure(
    db_session: Session,
    testing_session_local: sessionmaker[Session],
    test_upload_directory: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    task_runner = FakeBackgroundTaskRunner()

    processing_runtime = create_processing_runtime(
        testing_session_local=testing_session_local,
        task_runner=task_runner,
    )

    def fail_create_processing_job(
        db: Session,
        manual_id: int,
    ) -> ProcessingJob:
        del db, manual_id

        raise RuntimeError("Database persistence failed")

    monkeypatch.setattr(
        ingestion_service,
        "create_processing_job",
        fail_create_processing_job,
    )

    file = create_test_upload_file()

    with pytest.raises(
        RuntimeError,
        match="Database persistence failed",
    ):
        ingestion_service.ingest_manual(
            db=db_session,
            file=file,
            title="Test Manual",
            upload_directory=test_upload_directory,
            max_upload_size=10 * 1024 * 1024,
            processing_runtime=processing_runtime,
        )

    manuals = list(db_session.scalars(select(Manual)))

    processing_jobs = list(db_session.scalars(select(ProcessingJob)))

    uploaded_files = list(test_upload_directory.iterdir())

    assert manuals == []
    assert processing_jobs == []
    assert uploaded_files == []
    assert task_runner.tasks == []


def test_ingest_manual_does_not_submit_task_on_persistence_failure(
    db_session: Session,
    testing_session_local: sessionmaker[Session],
    test_upload_directory: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    task_runner = FakeBackgroundTaskRunner()

    processing_runtime = create_processing_runtime(
        testing_session_local=testing_session_local,
        task_runner=task_runner,
    )

    def fail_create_processing_job(
        db: Session,
        manual_id: int,
    ) -> ProcessingJob:
        del db, manual_id

        raise RuntimeError("Persistence failed")

    monkeypatch.setattr(
        ingestion_service,
        "create_processing_job",
        fail_create_processing_job,
    )

    file = create_test_upload_file()

    with pytest.raises(
        RuntimeError,
        match="Persistence failed",
    ):
        ingestion_service.ingest_manual(
            db=db_session,
            file=file,
            title=None,
            upload_directory=test_upload_directory,
            max_upload_size=10 * 1024 * 1024,
            processing_runtime=processing_runtime,
        )

    assert task_runner.tasks == []
