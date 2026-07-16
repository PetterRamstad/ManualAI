from pathlib import Path
from unittest.mock import patch

from app.models.manual import Manual
from app.models.processing_job import (
    ProcessingJob,
    ProcessingStatus,
)
from app.processing.orchestrator import ProcessingOrchestrator
from sqlalchemy.orm import Session, sessionmaker
from tests.helpers.processing import (
    FailingDocumentProcessor,
    SuccessfulDocumentProcessor,
)


def create_manual_and_job(
    db: Session,
    file_path: Path,
) -> tuple[Manual, ProcessingJob]:
    manual = Manual(
        original_filename="test-manual.pdf",
        stored_filename="stored-test-manual.pdf",
        file_path=str(file_path),
        mime_type="application/pdf",
        file_size=file_path.stat().st_size,
        title="Test Manual",
        status="uploaded",
    )

    db.add(manual)
    db.flush()

    processing_job = ProcessingJob(
        manual_id=manual.id,
        status=ProcessingStatus.PENDING,
    )

    db.add(processing_job)
    db.commit()

    db.refresh(manual)
    db.refresh(processing_job)

    return manual, processing_job


def test_orchestrator_completes_processing_job(
    testing_session_local: sessionmaker[Session],
    db_session: Session,
    tmp_path: Path,
) -> None:
    file_path = tmp_path / "test-manual.pdf"
    file_path.write_bytes(b"%PDF-1.7 test content")

    _, processing_job = create_manual_and_job(
        db=db_session,
        file_path=file_path,
    )

    document_processor = SuccessfulDocumentProcessor()

    orchestrator = ProcessingOrchestrator(
        session_factory=testing_session_local,
        document_processor=document_processor,
    )

    orchestrator.process_job(processing_job.id)

    db_session.expire_all()

    updated_job = db_session.get(
        ProcessingJob,
        processing_job.id,
    )

    assert updated_job is not None
    assert updated_job.status == ProcessingStatus.COMPLETED
    assert updated_job.started_at is not None
    assert updated_job.completed_at is not None
    assert updated_job.error_message is None


def test_orchestrator_processes_manual_file(
    testing_session_local: sessionmaker[Session],
    db_session: Session,
    tmp_path: Path,
) -> None:
    file_path = tmp_path / "test-manual.pdf"
    file_path.write_bytes(b"%PDF-1.7 test content")

    _, processing_job = create_manual_and_job(
        db=db_session,
        file_path=file_path,
    )

    document_processor = SuccessfulDocumentProcessor()

    orchestrator = ProcessingOrchestrator(
        session_factory=testing_session_local,
        document_processor=document_processor,
    )

    orchestrator.process_job(processing_job.id)

    assert len(document_processor.processed_manuals) == 1
    assert document_processor.processed_manuals[0].file_path == str(file_path)


def test_orchestrator_marks_failed_processing_job(
    testing_session_local: sessionmaker[Session],
    db_session: Session,
    tmp_path: Path,
) -> None:
    file_path = tmp_path / "test-manual.pdf"
    file_path.write_bytes(b"%PDF-1.7 test content")

    _, processing_job = create_manual_and_job(
        db=db_session,
        file_path=file_path,
    )

    document_processor = FailingDocumentProcessor(
        error_message="Test extraction failure",
    )

    orchestrator = ProcessingOrchestrator(
        session_factory=testing_session_local,
        document_processor=document_processor,
    )

    orchestrator.process_job(processing_job.id)

    db_session.expire_all()

    updated_job = db_session.get(
        ProcessingJob,
        processing_job.id,
    )

    assert updated_job is not None
    assert updated_job.status == ProcessingStatus.FAILED
    assert updated_job.started_at is not None
    assert updated_job.completed_at is not None
    assert updated_job.error_message == "Test extraction failure"


def test_orchestrator_handles_missing_processing_job(
    testing_session_local: sessionmaker[Session],
) -> None:
    document_processor = SuccessfulDocumentProcessor()

    orchestrator = ProcessingOrchestrator(
        session_factory=testing_session_local,
        document_processor=document_processor,
    )

    orchestrator.process_job(999)

    assert document_processor.processed_manuals == []


def test_orchestrator_logs_missing_processing_job(
    testing_session_local: sessionmaker[Session],
) -> None:
    document_processor = SuccessfulDocumentProcessor()

    orchestrator = ProcessingOrchestrator(
        session_factory=testing_session_local,
        document_processor=document_processor,
    )

    with patch("app.processing.orchestrator.logger.warning") as mock_warning:
        orchestrator.process_job(999)

    mock_warning.assert_called_once_with(
        "Processing job not found: job_id=%s",
        999,
    )
