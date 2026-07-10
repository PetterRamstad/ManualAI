from pathlib import Path

from app.models.manual import Manual
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session


def test_upload_valid_pdf_returns_201(
    client: TestClient,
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
        data={
            "title": "Test Manual",
        },
    )

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["original_filename"] == "test-manual.pdf"
    assert response_data["title"] == "Test Manual"
    assert response_data["mime_type"] == "application/pdf"
    assert response_data["status"] == "uploaded"
    
def test_uploaded_manual_is_stored_in_database(
    client: TestClient,
    db_session: Session,
) -> None:
    client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "test-manual.pdf",
                b"%PDF-1.7 test content",
                "application/pdf",
            )
        },
    )

    manual = db_session.scalar(select(Manual))

    assert manual is not None
    assert manual.original_filename == "test-manual.pdf"
    assert manual.mime_type == "application/pdf"
    assert manual.status == "uploaded"

def test_uploaded_manual_is_stored_on_filesystem(
    client: TestClient,
    test_upload_directory: Path,
) -> None:
    client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "test-manual.pdf",
                b"%PDF-1.7 test content",
                "application/pdf",
            )
        },
    )

    uploaded_files = list(test_upload_directory.iterdir())

    assert len(uploaded_files) == 1
    assert uploaded_files[0].suffix == ".pdf"

def test_upload_empty_file_returns_400(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "empty.pdf",
                b"",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Uploaded file is empty."
    }

def test_upload_invalid_pdf_returns_415(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "fake.pdf",
                b"This is not a PDF.",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 415
    assert response.json() == {
        "detail": "Uploaded file is not a valid PDF."
    }

def test_upload_non_pdf_content_type_returns_415(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "manual.txt",
                b"%PDF-1.7 test content",
                "text/plain",
            )
        },
    )

    assert response.status_code == 415
    assert response.json() == {
        "detail": "Only PDF files are supported."
    }
    
def test_invalid_pdf_is_not_stored(
    client: TestClient,
    db_session: Session,
    test_upload_directory: Path,
) -> None:
    client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "fake.pdf",
                b"This is not a PDF.",
                "application/pdf",
            )
        },
    )

    manual = db_session.scalar(select(Manual))
    uploaded_files = list(test_upload_directory.iterdir())

    assert manual is None
    assert uploaded_files == []
    
def test_upload_oversized_pdf_returns_413(
    client: TestClient,
    db_session: Session,
    test_upload_directory: Path,
    small_upload_limit: None,
) -> None:
    oversized_content = b"%PDF-" + b"x" * (2 * 1024 * 1024)

    response = client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "oversized.pdf",
                oversized_content,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 413
    assert response.json() == {
        "detail": "Uploaded file exceeds the maximum allowed size."
    }

    manual = db_session.scalar(select(Manual))
    uploaded_files = list(test_upload_directory.iterdir())

    assert manual is None
    assert uploaded_files == []
    
def test_get_manuals_returns_empty_list(
    client: TestClient,
) -> None:
    response = client.get("/api/v1/manuals")

    assert response.status_code == 200
    assert response.json() == []

def test_get_manuals_returns_uploaded_manuals(
    client: TestClient,
) -> None:
    client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "manual-one.pdf",
                b"%PDF-1.7 first manual",
                "application/pdf",
            )
        },
        data={
            "title": "First Manual",
        },
    )

    client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "manual-two.pdf",
                b"%PDF-1.7 second manual",
                "application/pdf",
            )
        },
        data={
            "title": "Second Manual",
        },
    )

    response = client.get("/api/v1/manuals")

    assert response.status_code == 200

    response_data = response.json()

    assert len(response_data) == 2

    assert response_data[0]["original_filename"] == "manual-two.pdf"
    assert response_data[0]["title"] == "Second Manual"

    assert response_data[1]["original_filename"] == "manual-one.pdf"
    assert response_data[1]["title"] == "First Manual"
    
def test_get_manual_by_id_returns_manual(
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
        data={
            "title": "Test Manual",
        },
    )

    manual_id = upload_response.json()["id"]

    response = client.get(
        f"/api/v1/manuals/{manual_id}"
    )

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["id"] == manual_id
    assert response_data["original_filename"] == "test-manual.pdf"
    assert response_data["title"] == "Test Manual"
    assert response_data["status"] == "uploaded"
    
def test_get_missing_manual_returns_404(
    client: TestClient,
) -> None:
    response = client.get(
        "/api/v1/manuals/999"
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Manual not found."
    }

def test_get_manual_with_invalid_id_returns_422(
    client: TestClient,
) -> None:
    response = client.get(
        "/api/v1/manuals/not-an-integer"
    )

    assert response.status_code == 422

def test_download_manual_returns_file(
    client: TestClient,
) -> None:
    file_content = b"%PDF-1.7 test content"

    upload_response = client.post(
        "/api/v1/manuals",
        files={
            "file": (
                "test-manual.pdf",
                file_content,
                "application/pdf",
            )
        },
    )

    manual_id = upload_response.json()["id"]

    response = client.get(
        f"/api/v1/manuals/{manual_id}/download"
    )

    assert response.status_code == 200
    assert response.content == file_content
    assert response.headers["content-type"] == "application/pdf"
    assert "test-manual.pdf" in response.headers["content-disposition"]

def test_download_missing_manual_returns_404(
    client: TestClient,
) -> None:
    response = client.get(
        "/api/v1/manuals/999/download"
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Manual not found."
    }

def test_download_missing_manual_file_returns_404(
    client: TestClient,
    db_session: Session,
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

    manual = db_session.get(Manual, manual_id)

    assert manual is not None

    file_path = Path(manual.file_path)
    file_path.unlink()

    response = client.get(
        f"/api/v1/manuals/{manual_id}/download"
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Manual file not found."
    }

def test_delete_manual_returns_204(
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

    response = client.delete(
        f"/api/v1/manuals/{manual_id}"
    )

    assert response.status_code == 204
    assert response.content == b""

def test_delete_manual_removes_file(
    client: TestClient,
    db_session: Session,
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

    manual = db_session.get(Manual, manual_id)

    assert manual is not None

    file_path = Path(manual.file_path)

    assert file_path.is_file()

    client.delete(
        f"/api/v1/manuals/{manual_id}"
    )

    assert not file_path.exists()

def test_delete_missing_manual_returns_404(
    client: TestClient,
) -> None:
    response = client.delete(
        "/api/v1/manuals/999"
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Manual not found."
    }

def test_delete_manual_with_missing_file_returns_204(
    client: TestClient,
    db_session: Session,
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

    manual = db_session.get(Manual, manual_id)

    assert manual is not None

    file_path = Path(manual.file_path)
    file_path.unlink()

    response = client.delete(
        f"/api/v1/manuals/{manual_id}"
    )

    assert response.status_code == 204

    deleted_manual = db_session.get(Manual, manual_id)

    assert deleted_manual is None