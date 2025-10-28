"""
Testes para API REST.
"""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Cliente de teste FastAPI."""
    from src.main import app

    return TestClient(app)


def test_root_endpoint(client):
    """Testa endpoint raiz."""
    response = client.get("/")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "running"
    assert "version" in data


def test_health_check(client):
    """Testa health check."""
    response = client.get("/api/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_list_tools(client):
    """Testa listagem de ferramentas."""
    response = client.get("/api/tools")

    assert response.status_code == 200
    data = response.json()
    assert "tools" in data
    assert "count" in data
    assert data["count"] > 0


def test_document_stats(client):
    """Testa endpoint de estatísticas."""
    response = client.get("/api/documents/stats")

    assert response.status_code == 200
    data = response.json()
    assert "collection_name" in data
    assert "document_count" in data


def test_chat_endpoint_missing_message(client):
    """Testa chat sem mensagem."""
    response = client.post("/api/chat", json={})

    assert response.status_code == 422  # Validation error


def test_upload_document(client):
    """Testa upload de documento."""
    response = client.post(
        "/api/documents/upload",
        json={
            "content": "Este é um documento de teste",
            "metadata": {"source": "test"},
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["num_chunks"] > 0

