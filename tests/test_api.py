from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert "application" in data


def test_dashboard_page():
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_invalid_document_chat_page():
    response = client.get("/chat/999999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."