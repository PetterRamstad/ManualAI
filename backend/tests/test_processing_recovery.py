from datetime import UTC, datetime
from pathlib import Path

from app.models.manual import Manual
from app.models.processing_job import (
    ProcessingJob,
    ProcessingStatus,
)
from app.processing.document_processor import (
    PlaceholderDocumentProcessor,
)
from app.processing.orchestrator import ProcessingOrchestrator
from app.processing.recovery import ProcessingRecoveryService
from app.processing.runtime import ProcessingRuntime
from sqlalchemy.orm import Session, sessionmaker
from tests.helpers.background import FakeBackgroundTaskRunner


def create_manual(
    db: Session,
    tmp_path: Path,
    stored_filename: str,
) -> Manual:
    file_path = tmp_path / stored_filename
    file_path.write_bytes(b"%PDF-1.7 test content")

    manual = Manual(
        original_filename=stored_filename,
        stored_filename=stored_filename,
        file_path=str(file_path),
        mime_type="application/pdf",
        file_size=file_path.stat().st_size,
        title=None,
        status="uploaded",
    )

    db.add(manual)
    db.flush()

    return manual


def create_processing_job(
    db: Session,
    manual_id: int,
    status: ProcessingStatus,
) -> ProcessingJob:
    processing_job = ProcessingJob(
        manual_id=manual_id,
        status=status,
    )

    if status == ProcessingStatus.PROCESSING:
        processing_job.started_at = datetime.now(UTC)

    db.add(processing_job)
    db.commit()
    db.refresh(processing_job)

    return processing_job


def create_recovery_service(
    testing_session_local: sessionmaker[Session],
    task_runner: FakeBackgroundTaskRunner,
) -> ProcessingRecoveryService:
    document_processor = PlaceholderDocumentProcessor()

    orchestrator = ProcessingOrchestrator(
        session_factory=testing_session_local,
        document_processor=document_processor,
    )

    processing_runtime = ProcessingRuntime(
        task_runner=task_runner,
        orchestrator=orchestrator,
    )

    return ProcessingRecoveryService(
        session_factory=testing_session_local,
        processing_runtime=processing_runtime,
    )


def test_recovery_resubmits_pending_job(
    testing_session_local: sessionmaker[Session],
    db_session: Session,
    tmp_path: Path,
) -> None:
    manual = create_manual(
        db=db_session,
        tmp_path=tmp_path,
        stored_filename="pending.pdf",
    )

    create_processing_job(
        db=db_session,
        manual_id=manual.id,
        status=ProcessingStatus.PENDING,
    )

    task_runner = FakeBackgroundTaskRunner()

    recovery_service = create_recovery_service(
        testing_session_local=testing_session_local,
        task_runner=task_runner,
    )

    recovery_service.recover()

    assert len(task_runner.tasks) == 1


def test_recovery_resets_and_resubmits_processing_job(
    testing_session_local: sessionmaker[Session],
    db_session: Session,
    tmp_path: Path,
) -> None:
    manual = create_manual(
        db=db_session,
        tmp_path=tmp_path,
        stored_filename="processing.pdf",
    )

    processing_job = create_processing_job(
        db=db_session,
        manual_id=manual.id,
        status=ProcessingStatus.PROCESSING,
    )

    task_runner = FakeBackgroundTaskRunner()

    recovery_service = create_recovery_service(
        testing_session_local=testing_session_local,
        task_runner=task_runner,
    )

    recovery_service.recover()

    db_session.expire_all()

    updated_job = db_session.get(
        ProcessingJob,
        processing_job.id,
    )

    assert updated_job is not None
    assert updated_job.status == ProcessingStatus.PENDING
    assert updated_job.started_at is None
    assert updated_job.completed_at is None
    assert updated_job.error_message is None
    assert len(task_runner.tasks) == 1


def test_recovery_ignores_completed_job(
    testing_session_local: sessionmaker[Session],
    db_session: Session,
    tmp_path: Path,
) -> None:
    manual = create_manual(
        db=db_session,
        tmp_path=tmp_path,
        stored_filename="completed.pdf",
    )

    create_processing_job(
        db=db_session,
        manual_id=manual.id,
        status=ProcessingStatus.COMPLETED,
    )

    task_runner = FakeBackgroundTaskRunner()

    recovery_service = create_recovery_service(
        testing_session_local=testing_session_local,
        task_runner=task_runner,
    )

    recovery_service.recover()

    assert task_runner.tasks == []


def test_recovery_ignores_failed_job(
    testing_session_local: sessionmaker[Session],
    db_session: Session,
    tmp_path: Path,
) -> None:
    manual = create_manual(
        db=db_session,
        tmp_path=tmp_path,
        stored_filename="failed.pdf",
    )

    create_processing_job(
        db=db_session,
        manual_id=manual.id,
        status=ProcessingStatus.FAILED,
    )

    task_runner = FakeBackgroundTaskRunner()

    recovery_service = create_recovery_service(
        testing_session_local=testing_session_local,
        task_runner=task_runner,
    )

    recovery_service.recover()

    assert task_runner.tasks == []
