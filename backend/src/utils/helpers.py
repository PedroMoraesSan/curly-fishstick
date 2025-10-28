"""
Funções auxiliares do sistema.
"""

import hashlib
import uuid
from datetime import datetime
from typing import Any


def generate_session_id() -> str:
    """
    Gera um ID único para sessão.

    Returns:
        UUID v4 como string.
    """
    return str(uuid.uuid4())


def generate_request_id() -> str:
    """
    Gera um ID único para requisição.

    Returns:
        UUID v4 como string.
    """
    return str(uuid.uuid4())


def hash_text(text: str) -> str:
    """
    Gera hash SHA256 de um texto.

    Args:
        text: Texto para fazer hash.

    Returns:
        Hash hexadecimal.
    """
    return hashlib.sha256(text.encode()).hexdigest()


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Trunca texto adicionando sufixo se necessário.

    Args:
        text: Texto para truncar.
        max_length: Comprimento máximo.
        suffix: Sufixo a adicionar quando truncado.

    Returns:
        Texto truncado.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def format_timestamp(dt: datetime | None = None) -> str:
    """
    Formata timestamp em ISO 8601.

    Args:
        dt: Datetime para formatar. Se None, usa datetime atual.

    Returns:
        String formatada.
    """
    if dt is None:
        dt = datetime.utcnow()
    return dt.isoformat() + "Z"


def safe_dict_get(data: dict[str, Any], key: str, default: Any = None) -> Any:
    """
    Obtém valor de dicionário de forma segura.

    Args:
        data: Dicionário.
        key: Chave a buscar.
        default: Valor padrão se chave não existe.

    Returns:
        Valor ou default.
    """
    try:
        return data.get(key, default)
    except (AttributeError, TypeError):
        return default


def format_docs_for_context(docs: list[dict[str, Any]]) -> str:
    """
    Formata documentos recuperados para contexto do LLM.

    Args:
        docs: Lista de documentos com 'content' e 'metadata'.

    Returns:
        String formatada com os documentos.
    """
    if not docs:
        return ""

    formatted = []
    for i, doc in enumerate(docs, 1):
        content = doc.get("content", "")
        metadata = doc.get("metadata", {})
        source = metadata.get("source", "Unknown")

        formatted.append(f"[Documento {i} - Fonte: {source}]\n{content}\n")

    return "\n---\n".join(formatted)

