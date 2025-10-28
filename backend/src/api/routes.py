"""
Rotas da API FastAPI.
"""

from fastapi import APIRouter, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from src import __version__
from src.api.schemas import (
    ChatRequest,
    ChatResponse,
    DocumentStatsResponse,
    DocumentUploadRequest,
    DocumentUploadResponse,
    HealthResponse,
    ToolInfo,
    ToolsListResponse,
)
from src.graph.workflow import build_graph, create_initial_state
from src.rag import DocumentLoader, get_vectorstore
from src.tools import get_available_tools
from src.utils.helpers import generate_session_id
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Cria router
router = APIRouter()

# Grafo global (compilado uma vez)
_graph = None


def get_graph():
    """Obtém ou cria o grafo LangGraph."""
    global _graph
    if _graph is None:
        logger.info("Compilando grafo LangGraph")
        _graph = build_graph()
    return _graph


@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Endpoint principal de chat.

    Args:
        request: Requisição com mensagem do usuário.

    Returns:
        Resposta do chatbot.
    """
    try:
        logger.info(f"Nova mensagem de chat: {request.message[:50]}...")

        # Gera session_id se não fornecido
        session_id = request.session_id or generate_session_id()

        # Cria estado inicial
        initial_state = create_initial_state(
            user_message=request.message,
            session_id=session_id,
        )

        # Obtém grafo
        graph = get_graph()

        # Executa grafo
        result = await graph.ainvoke(initial_state)

        # Extrai resposta
        response_text = result.get("final_response", "Desculpe, não consegui gerar uma resposta.")
        metadata = result.get("metadata", {})

        logger.info("Chat processado com sucesso")

        return ChatResponse(
            response=response_text,
            session_id=session_id,
            metadata=metadata,
        )

    except Exception as e:
        logger.error(f"Erro no chat: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao processar chat: {str(e)}")


@router.post("/chat/stream", tags=["Chat"])
async def chat_stream(request: ChatRequest):
    """
    Endpoint de chat com streaming (SSE).

    Args:
        request: Requisição com mensagem do usuário.

    Returns:
        Stream de resposta.
    """
    # TODO: Implementar streaming real com LangGraph
    # Por enquanto retorna erro
    raise HTTPException(
        status_code=501,
        detail="Streaming não implementado ainda",
    )


@router.get("/chat/history/{session_id}", tags=["Chat"])
async def get_chat_history(session_id: str):
    """
    Obtém histórico de uma sessão.

    Args:
        session_id: ID da sessão.

    Returns:
        Histórico de mensagens.
    """
    # TODO: Implementar persistência de histórico
    raise HTTPException(
        status_code=501,
        detail="Histórico não implementado ainda",
    )


@router.post(
    "/documents/upload",
    response_model=DocumentUploadResponse,
    tags=["Documents"],
)
async def upload_document(request: DocumentUploadRequest) -> DocumentUploadResponse:
    """
    Upload de documento para o vector store.

    Args:
        request: Conteúdo e metadados do documento.

    Returns:
        Resultado do upload.
    """
    try:
        logger.info("Recebendo upload de documento")

        # Carrega e processa documento
        loader = DocumentLoader()
        processed_docs = loader.load_text_content(
            content=request.content,
            metadata=request.metadata,
        )

        # Adiciona ao vector store
        vectorstore = get_vectorstore()
        texts = [doc["content"] for doc in processed_docs]
        metadatas = [doc["metadata"] for doc in processed_docs]

        vectorstore.add_documents(texts=texts, metadatas=metadatas)

        logger.info(f"Documento adicionado: {len(processed_docs)} chunks")

        return DocumentUploadResponse(
            success=True,
            num_chunks=len(processed_docs),
            message=f"Documento adicionado com sucesso ({len(processed_docs)} chunks)",
        )

    except Exception as e:
        logger.error(f"Erro no upload: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao fazer upload: {str(e)}")


@router.post("/documents/upload-file", tags=["Documents"])
async def upload_document_file(file: UploadFile):
    """
    Upload de arquivo de documento.

    Args:
        file: Arquivo enviado.

    Returns:
        Resultado do upload.
    """
    try:
        logger.info(f"Recebendo upload de arquivo: {file.filename}")

        # Lê conteúdo do arquivo
        content = await file.read()
        text_content = content.decode("utf-8")

        # Processa como texto
        loader = DocumentLoader()
        processed_docs = loader.load_text_content(
            content=text_content,
            metadata={"source": file.filename, "content_type": file.content_type},
        )

        # Adiciona ao vector store
        vectorstore = get_vectorstore()
        texts = [doc["content"] for doc in processed_docs]
        metadatas = [doc["metadata"] for doc in processed_docs]

        vectorstore.add_documents(texts=texts, metadatas=metadatas)

        logger.info(f"Arquivo adicionado: {len(processed_docs)} chunks")

        return DocumentUploadResponse(
            success=True,
            num_chunks=len(processed_docs),
            message=f"Arquivo {file.filename} adicionado com sucesso ({len(processed_docs)} chunks)",
        )

    except Exception as e:
        logger.error(f"Erro no upload de arquivo: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao fazer upload: {str(e)}")


@router.get(
    "/documents/stats",
    response_model=DocumentStatsResponse,
    tags=["Documents"],
)
async def get_document_stats() -> DocumentStatsResponse:
    """
    Obtém estatísticas do vector store.

    Returns:
        Estatísticas.
    """
    try:
        vectorstore = get_vectorstore()
        stats = vectorstore.get_stats()

        return DocumentStatsResponse(
            collection_name=stats["collection_name"],
            document_count=stats["document_count"],
            persist_directory=stats["persist_directory"],
        )

    except Exception as e:
        logger.error(f"Erro ao obter stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao obter estatísticas: {str(e)}")


@router.get("/tools", response_model=ToolsListResponse, tags=["Tools"])
async def list_tools() -> ToolsListResponse:
    """
    Lista ferramentas disponíveis.

    Returns:
        Lista de ferramentas.
    """
    try:
        tools = get_available_tools()

        tool_infos = [
            ToolInfo(
                name=tool["name"],
                description=tool["description"],
                parameters=tool["parameters"],
            )
            for tool in tools
        ]

        return ToolsListResponse(
            tools=tool_infos,
            count=len(tool_infos),
        )

    except Exception as e:
        logger.error(f"Erro ao listar tools: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao listar ferramentas: {str(e)}")


@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check() -> HealthResponse:
    """
    Health check do serviço.

    Returns:
        Status do serviço.
    """
    return HealthResponse(
        status="healthy",
        service="langgraph-chatbot-backend",
        version=__version__,
    )

