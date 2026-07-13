from pathlib import Path

from app.models.manual import Manual
from app.models.processing_job import (
    ProcessingJob,
    ProcessingStatus,
)
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session
from tests.helpers.background import FakeBackgroundTaskRunner


def test_upload_manual_creates_pending_processing_job(
    client: TestClient,
    db_session: Session,
) -> None:
    response = client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "test-manual.pdf",
                b"%PDF-1.7 test content",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201

    processing_job = db_session.scalar(select(ProcessingJob))

    assert processing_job is not None
    assert processing_job.status == ProcessingStatus.PENDING


def test_upload_manual_submits_background_task(
    client: TestClient,
    fake_task_runner: FakeBackgroundTaskRunner,
) -> None:
    response = client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "test-manual.pdf",
                b"%PDF-1.7 test content",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201
    assert len(fake_task_runner.tasks) == 1


def test_get_manual_processing_status(
    client: TestClient,
) -> None:
    upload_response = client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "test-manual.pdf",
                b"%PDF-1.7 test content",
                "application/pdf",
            )
        },
    )

    manual_id = upload_response.json()["id"]

    response = client.get(f"/api/v1/manuals/{manual_id}/processing")

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["manual_id"] == manual_id
    assert response_data["status"] == "pending"
    assert response_data["error_message"] is None
    assert response_data["started_at"] is None
    assert response_data["completed_at"] is None


def test_get_processing_status_for_missing_manual_returns_404(
    client: TestClient,
) -> None:
    response = client.get("/api/v1/manuals/999/processing")

    assert response.status_code == 404
    assert response.json() == {"detail": "Manual not found."}


def test_get_missing_processing_job_returns_404(
    client: TestClient,
    db_session: Session,
    tmp_path: Path,
) -> None:
    file_path = tmp_path / "manual.pdf"
    file_path.write_bytes(b"%PDF-1.7 test content")

    manual = Manual(
        original_filename="manual.pdf",
        stored_filename="stored-manual.pdf",
        file_path=str(file_path),
        mime_type="application/pdf",
        file_size=file_path.stat().st_size,
        title=None,
        status="uploaded",
    )

    db_session.add(manual)
    db_session.commit()
    db_session.refresh(manual)

    response = client.get(f"/api/v1/manuals/{manual.id}/processing")

    assert response.status_code == 404
    assert response.json() == {"detail": "Processing job not found."}
