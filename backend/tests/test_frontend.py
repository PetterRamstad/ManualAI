from fastapi.testclient import TestClient


def test_frontend_returns_200(
    client: TestClient,
) -> None:
    response = client.get("/")

    assert response.status_code == 200


def test_frontend_returns_html(
    client: TestClient,
) -> None:
    response = client.get("/")

    assert "text/html" in response.headers["content-type"]


def test_frontend_contains_application_title(
    client: TestClient,
) -> None:
    response = client.get("/")

    assert "ManualAI" in response.text


def test_frontend_contains_upload_form(
    client: TestClient,
) -> None:
    response = client.get("/")

    assert 'id="upload-form"' in response.text
    assert 'id="manual-title"' in response.text
    assert 'id="manual-file"' in response.text
    assert 'id="upload-button"' in response.text


def test_frontend_contains_manual_library(
    client: TestClient,
) -> None:
    response = client.get("/")

    assert 'id="manual-list"' in response.text
    assert 'id="refresh-button"' in response.text


def test_stylesheet_is_served(
    client: TestClient,
) -> None:
    response = client.get("/static/css/styles.css")

    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]


def test_application_javascript_is_served(
    client: TestClient,
) -> None:
    response = client.get("/static/js/app.js")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]


def test_api_javascript_is_served(
    client: TestClient,
) -> None:
    response = client.get("/static/js/api.js")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]


def test_frontend_references_static_assets(
    client: TestClient,
) -> None:
    response = client.get("/")

    assert "/static/css/styles.css" in response.text
    assert "/static/js/app.js" in response.text


def test_frontend_and_api_are_served_by_same_application(
    client: TestClient,
) -> None:
    frontend_response = client.get("/")
    api_response = client.get("/api/v1/manuals")

    assert frontend_response.status_code == 200
    assert api_response.status_code == 200
