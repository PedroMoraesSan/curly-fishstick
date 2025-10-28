"""
Testes para configurações.
"""

import pytest
from pydantic import ValidationError

from src.config.settings import Settings


def test_settings_with_valid_env(monkeypatch):
    """Testa configurações com variáveis válidas."""
    monkeypatch.setenv("GROQ_API_KEY", "test_groq_key")
    monkeypatch.setenv("COHERE_API_KEY", "test_cohere_key")

    settings = Settings()

    assert settings.groq_api_key == "test_groq_key"
    assert settings.cohere_api_key == "test_cohere_key"
    assert settings.model_name == "llama-3.3-70b-versatile"


def test_settings_missing_api_key(monkeypatch):
    """Testa que API keys ausentes geram erro."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("COHERE_API_KEY", raising=False)

    with pytest.raises(ValidationError):
        Settings()


def test_settings_properties(monkeypatch):
    """Testa propriedades das configurações."""
    monkeypatch.setenv("GROQ_API_KEY", "test_key")
    monkeypatch.setenv("COHERE_API_KEY", "test_key")
    monkeypatch.setenv("ENVIRONMENT", "development")

    settings = Settings()

    assert settings.is_development is True
    assert settings.is_production is False
    assert settings.chroma_persist_path.name == "vectorstore"

