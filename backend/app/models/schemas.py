"""Modelos Pydantic para requisições e respostas da API."""
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field
from datetime import datetime


class ChatMessage(BaseModel):
    """Modelo para mensagem do chat."""
    role: str = Field(..., description="Role da mensagem: user ou assistant")
    content: str = Field(..., description="Conteúdo da mensagem")
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    """Modelo para requisição de chat."""
    message: str = Field(..., description="Mensagem do usuário")
    session_id: Optional[str] = Field(None, description="ID da sessão de chat")
    use_rag: bool = Field(True, description="Usar RAG na resposta")
    use_tools: bool = Field(True, description="Permitir uso de ferramentas")


class ChatResponse(BaseModel):
    """Modelo para resposta do chat."""
    response: str = Field(..., description="Resposta do agente")
    session_id: str = Field(..., description="ID da sessão")
    tools_used: List[str] = Field(default_factory=list, description="Ferramentas utilizadas")
    rag_docs_count: int = Field(0, description="Quantidade de documentos RAG consultados")
    metadata: Optional[Dict[str, Any]] = None


class RAGDocument(BaseModel):
    """Modelo para documento RAG."""
    content: str = Field(..., description="Conteúdo do documento")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class IngestResponse(BaseModel):
    """Modelo para resposta de ingestão de documentos."""
    success: bool
    documents_ingested: int
    message: str


class ToolInfo(BaseModel):
    """Modelo para informações de uma ferramenta."""
    name: str
    description: str
    parameters: Optional[Dict[str, Any]] = None
