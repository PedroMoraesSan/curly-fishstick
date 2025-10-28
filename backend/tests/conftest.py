"""
Fixtures para testes pytest.
"""

import tempfile
from pathlib import Path
from typing import Generator
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Cria diretório temporário para testes."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def mock_llm():
    """Mock do LLM Groq."""
    mock = AsyncMock()
    mock.ainvoke.return_value = "Resposta mockada do LLM"
    return mock


@pytest.fixture
def mock_embeddings():
    """Mock de embeddings."""
    mock = MagicMock()
    mock.embed_query.return_value = [0.1] * 768  # Embedding mock
    mock.embed_documents.return_value = [[0.1] * 768] * 3
    return mock


@pytest.fixture
def mock_vectorstore():
    """Mock do vector store."""
    mock = MagicMock()
    mock.similarity_search.return_value = [
        {
            "content": "Documento mock 1",
            "metadata": {"source": "test.txt"},
        }
    ]
    mock.add_documents.return_value = ["id1", "id2", "id3"]
    mock.get_stats.return_value = {
        "collection_name": "test",
        "document_count": 10,
        "persist_directory": "/tmp/test",
    }
    return mock


@pytest.fixture
def sample_documents() -> list[dict]:
    """Documentos de exemplo para testes."""
    return [
        {
            "content": "Teste de documento 1 sobre Python",
            "metadata": {"source": "doc1.txt"},
        },
        {
            "content": "Teste de documento 2 sobre FastAPI",
            "metadata": {"source": "doc2.txt"},
        },
        {
            "content": "Teste de documento 3 sobre LangChain",
            "metadata": {"source": "doc3.txt"},
        },
    ]


@pytest.fixture
def test_client():
    """Cliente de teste FastAPI."""
    from src.main import app

    return TestClient(app)


@pytest.fixture
def mock_graph_state():
    """Estado mock do grafo."""
    from src.graph.state import GraphState

    return GraphState(
        messages=[],
        context="",
        tool_calls=[],
        mcp_data={},
        next_step="",
        session_id="test-session",
        metadata={},
        user_message="Olá",
        final_response="",
    )

