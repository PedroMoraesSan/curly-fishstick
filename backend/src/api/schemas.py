"""
Schemas Pydantic para API.
"""

from typing import Any

from pydantic import BaseModel, Field


class Message(BaseModel):
    """Estrutura de mensagem."""

    role: str = Field(..., description="Papel (user/assistant)")
    content: str = Field(..., description="Conteúdo da mensagem")


class ChatRequest(BaseModel):
    """Request para chat."""

    message: str = Field(..., description="Mensagem do usuário", min_length=1)
    session_id: str | None = Field(None, description="ID da sessão (opcional)")
    use_rag: bool = Field(True, description="Se deve usar RAG")
    use_tools: bool = Field(True, description="Se deve usar tools")


class ChatResponse(BaseModel):
    """Response do chat."""

    response: str = Field(..., description="Resposta do assistente")
    session_id: str = Field(..., description="ID da sessão")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Metadados da execução")


class DocumentUploadRequest(BaseModel):
    """Request para upload de documento."""

    content: str = Field(..., description="Conteúdo do documento")
    metadata: dict[str, Any] | None = Field(None, description="Metadados opcionais")


class DocumentUploadResponse(BaseModel):
    """Response de upload de documento."""

    success: bool = Field(..., description="Se o upload foi bem sucedido")
    num_chunks: int = Field(..., description="Número de chunks criados")
    message: str = Field(..., description="Mensagem de status")


class DocumentStatsResponse(BaseModel):
    """Response de estatísticas de documentos."""

    collection_name: str = Field(..., description="Nome da coleção")
    document_count: int = Field(..., description="Número de documentos")
    persist_directory: str = Field(..., description="Diretório de persistência")


class HealthResponse(BaseModel):
    """Response de health check."""

    status: str = Field(..., description="Status do serviço")
    service: str = Field(..., description="Nome do serviço")
    version: str = Field(..., description="Versão")


class ToolInfo(BaseModel):
    """Informações de uma ferramenta."""

    name: str = Field(..., description="Nome da ferramenta")
    description: str = Field(..., description="Descrição da ferramenta")
    parameters: str = Field(..., description="Schema dos parâmetros")


class ToolsListResponse(BaseModel):
    """Response de listagem de ferramentas."""

    tools: list[ToolInfo] = Field(..., description="Lista de ferramentas disponíveis")
    count: int = Field(..., description="Número de ferramentas")

