
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.database import Base, get_db
from backend.app.models import Document


# Temporary in-memory SQLite database
@pytest.fixture
def test_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


# Override the real database dependency
@pytest.fixture
def client(test_db):
    def override_get_db():
        try:
            yield test_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    test_client = TestClient(app)

    yield test_client

    app.dependency_overrides.clear()


# Helper to create a test document
def create_test_document(db, file_path):
    document = Document(
        filename="test_document.pdf",
        file_path=str(file_path),
        status="indexed",
        page_count=2,
        extracted_text="Sample PDF content"
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def test_get_documents(client, test_db, tmp_path):
    pdf_path = tmp_path / "test_document.pdf"
    pdf_path.write_bytes(b"%PDF-test")

    create_test_document(test_db, pdf_path)

    response = client.get("/api/documents/")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["documents"][0]["filename"] == "test_document.pdf"
    assert data["documents"][0]["status"] == "indexed"


def test_get_document_stats(client, monkeypatch):
    from backend.app.routes import document_routes

    monkeypatch.setattr(
        document_routes.collection,
        "count",
        lambda: 5
    )

    response = client.get("/api/documents/stats")

    assert response.status_code == 200

    data = response.json()

    assert data["document_count"] == 0
    assert data["session_count"] == 0
    assert data["vector_count"] == 5


def test_preview_document(client, test_db, tmp_path):
    pdf_path = tmp_path / "preview.pdf"
    pdf_path.write_bytes(b"%PDF-test-content")

    document = create_test_document(test_db, pdf_path)

    response = client.get(
        f"/api/documents/{document.id}/preview"
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content == b"%PDF-test-content"
    assert "inline" in response.headers["content-disposition"]


def test_download_document(client, test_db, tmp_path):
    pdf_path = tmp_path / "download.pdf"
    pdf_path.write_bytes(b"%PDF-test-content")

    document = create_test_document(test_db, pdf_path)

    response = client.get(
        f"/api/documents/{document.id}/download"
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content == b"%PDF-test-content"
    assert "test_document.pdf" in response.headers["content-disposition"]


def test_delete_document(client, test_db, tmp_path, monkeypatch):
    from backend.app.routes import document_routes

    pdf_path = tmp_path / "delete.pdf"
    pdf_path.write_bytes(b"%PDF-test-content")

    document = create_test_document(test_db, pdf_path)
    document_id = document.id

    monkeypatch.setattr(
        document_routes,
        "delete_document_vectors",
        lambda document_id: None
    )

    response = client.delete(
        f"/api/documents/{document_id}"
    )

    assert response.status_code == 200
    assert response.json()["document_id"] == document_id
    assert test_db.query(Document).filter(
        Document.id == document_id
    ).first() is None

    assert not pdf_path.exists()


def test_preview_missing_document(client):
    response = client.get("/api/documents/999999/preview")

    assert response.status_code == 404


def test_download_missing_document(client):
    response = client.get("/api/documents/999999/download")

    assert response.status_code == 404


def test_delete_missing_document(client):
    response = client.delete("/api/documents/999999")

    assert response.status_code == 404
