"""
Entry point da aplicação FastAPI.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src import __version__
from src.api.middleware import ErrorHandlingMiddleware, RequestLoggingMiddleware
from src.api.routes import router
from src.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gerencia o ciclo de vida da aplicação.

    Args:
        app: Instância do FastAPI.
    """
    # Startup
    logger.info("=" * 80)
    logger.info("🚀 Iniciando LangGraph Chatbot Backend")
    logger.info(f"📦 Versão: {__version__}")
    logger.info("=" * 80)

    settings = get_settings()

    logger.info(f"⚙️  Ambiente: {settings.environment}")
    logger.info(f"🤖 Modelo LLM: {settings.model_name}")
    logger.info(f"🔍 Vector Store: ChromaDB ({settings.chroma_collection_name})")
    logger.info(f"📊 Log Level: {settings.log_level}")

    # Garante que diretórios existem
    settings.ensure_directories()
    logger.info("✅ Diretórios verificados")

    # Pré-compila o grafo LangGraph
    try:
        from src.api.routes import get_graph

        get_graph()
        logger.info("✅ Grafo LangGraph compilado")
    except Exception as e:
        logger.error(f"❌ Erro ao compilar grafo: {str(e)}")

    logger.info("=" * 80)
    logger.info("✨ Aplicação pronta para receber requisições")
    logger.info("=" * 80)

    yield

    # Shutdown
    logger.info("=" * 80)
    logger.info("👋 Encerrando LangGraph Chatbot Backend")
    logger.info("=" * 80)


# Cria aplicação FastAPI
app = FastAPI(
    title="LangGraph Chatbot Backend",
    description=(
        "Backend avançado de chatbot com LangGraph, RAG, Tools e MCP. "
        "Utiliza Groq para LLM, Cohere para embeddings e ChromaDB como vector store."
    ),
    version=__version__,
    lifespan=lifespan,
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc",  # ReDoc
)

# Configurações
settings = get_settings()

# ============================================================================
# Middlewares
# ============================================================================

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# Logging de requisições
app.add_middleware(RequestLoggingMiddleware)

# Tratamento de erros
app.add_middleware(ErrorHandlingMiddleware)

# ============================================================================
# Routers
# ============================================================================

# Inclui rotas da API
app.include_router(router, prefix="/api")

# ============================================================================
# Root endpoint
# ============================================================================


@app.get("/", tags=["Root"])
async def root():
    """
    Endpoint raiz.

    Returns:
        Informações básicas da API.
    """
    return {
        "service": "LangGraph Chatbot Backend",
        "version": __version__,
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/api/health",
    }


# ============================================================================
# Execução direta
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    logger.info("Iniciando servidor via execução direta")

    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.is_development,
        log_level=settings.log_level.lower(),
    )

