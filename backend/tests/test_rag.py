from fastapi.testclient import TestClient


def test_query_returns_generated_response(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/rag/query",
        json={
            "query": "What is ManualAI?",
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "answer": "Generated answer.",
        "citations": [],
    }


def test_empty_query_returns_validation_error(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/rag/query",
        json={
            "query": "",
        },
    )

    assert response.status_code == 422
