"""Endpoints da API para chat."""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from langchain_core.messages import HumanMessage
import uuid
import logging

from app.models.schemas import (
    ChatRequest, ChatResponse, 
    ToolInfo, RAGDocument, IngestResponse
)
from app.agents.graph import create_agent_graph
from app.agents.state import AgentState
from app.tools import get_tools_info
from app.rag.embeddings import EmbeddingModel
from app.rag.vectorstore import VectorStore
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])

# Grafo do agente (singleton)
agent_graph = None
vectorstore = None
embedding_model = None

def get_graph():
    """Obtém ou cria o grafo do agente."""
    global agent_graph
    if agent_graph is None:
        logger.info("Criando grafo do agente...")
        agent_graph = create_agent_graph()
    return agent_graph

def get_vectorstore():
    """Obtém ou cria o vectorstore."""
    global vectorstore
    if vectorstore is None:
        vectorstore = VectorStore(persist_directory=settings.vectorstore_path)
    return vectorstore

def get_embedding_model():
    """Obtém ou cria o modelo de embeddings."""
    global embedding_model
    if embedding_model is None:
        embedding_model = EmbeddingModel()
    return embedding_model


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Endpoint principal para enviar mensagens ao chatbot.
    
    Args:
        request: Dados da requisição (mensagem, session_id, flags)
    
    Returns:
        Resposta do chatbot com metadados
    """
    try:
        logger.info(f"Nova mensagem: {request.message[:50]}...")
        
        # Gera ou usa session_id
        session_id = request.session_id or str(uuid.uuid4())
        
        # Obtém o grafo
        graph = get_graph()
        
        # Estado inicial
        initial_state: AgentState = {
            "messages": [HumanMessage(content=request.message)],
            "context": "",
            "retrieved_docs": [],
            "tool_results": [],
            "needs_rag": request.use_rag,
            "needs_tools": request.use_tools,
            "tools_to_use": [],
            "session_id": session_id
        }
        
        # Executa o grafo
        result = graph.invoke(initial_state)
        
        # Extrai informações
        tools_used = [tr["tool"] for tr in result.get("tool_results", [])]
        rag_docs_count = len(result.get("retrieved_docs", []))
        
        # Última mensagem (resposta do agente)
        response_message = result["messages"][-1].content
        
        return ChatResponse(
            response=response_message,
            session_id=session_id,
            tools_used=tools_used,
            rag_docs_count=rag_docs_count,
            metadata={
                "needs_rag": result.get("needs_rag"),
                "needs_tools": result.get("needs_tools"),
                "tools_to_use": result.get("tools_to_use")
            }
        )
        
    except Exception as e:
        logger.error(f"Erro ao processar chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tools", response_model=List[ToolInfo])
async def list_tools():
    """
    Lista todas as ferramentas disponíveis.
    
    Returns:
        Lista de informações sobre as ferramentas
    """
    try:
        tools_info = get_tools_info()
        return tools_info
    except Exception as e:
        logger.error(f"Erro ao listar ferramentas: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/rag/ingest", response_model=IngestResponse)
async def ingest_documents(documents: List[RAGDocument]):
    """
    Ingere documentos no sistema RAG.
    
    Args:
        documents: Lista de documentos para indexar
    
    Returns:
        Confirmação e estatísticas de ingestão
    """
    try:
        if not documents:
            raise HTTPException(status_code=400, detail="Nenhum documento fornecido")
        
        # Prepara documentos
        texts = [doc.content for doc in documents]
        metadatas = [
            {"source": doc.metadata.get("source", "unknown"), **doc.metadata}
            for doc in documents
        ]
        
        # Gera embeddings
        embedding_model = get_embedding_model()
        embeddings = embedding_model.embed_documents(texts)
        
        # Adiciona ao vectorstore
        vectorstore = get_vectorstore()
        vectorstore.add_documents(texts, embeddings, metadatas)
        
        return IngestResponse(
            success=True,
            documents_ingested=len(documents),
            message=f"{len(documents)} documentos indexados com sucesso"
        )
        
    except Exception as e:
        logger.error(f"Erro ao ingerir documentos: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rag/stats")
async def rag_stats():
    """
    Retorna estatísticas do sistema RAG.
    
    Returns:
        Estatísticas do vectorstore
    """
    try:
        vectorstore = get_vectorstore()
        stats = vectorstore.get_collection_stats()
        return stats
    except Exception as e:
        logger.error(f"Erro ao obter estatísticas: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """
    Health check da API.
    
    Returns:
        Status da API
    """
    return {
        "status": "healthy",
        "service": "lang-graph-chatbot",
        "version": "1.0.0"
    }
