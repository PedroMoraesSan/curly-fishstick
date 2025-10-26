"""Aplicação FastAPI principal."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from scalar_fastapi import get_scalar_api_reference
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.routers import chat

# Configura logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação."""
    # Startup
    logger.info("=" * 50)
    logger.info("🚀 LangGraph Chatbot API iniciada!")
    logger.info(f"   Environment: {settings.environment}")
    logger.info(f"   Model: {settings.model_name}")
    logger.info(f"   VectorStore: {settings.vectorstore_path}")
    logger.info("=" * 50)
    yield
    # Shutdown
    logger.info("👋 LangGraph Chatbot API encerrada")


# Cria a aplicação FastAPI
app = FastAPI(
    title="LangGraph Chatbot API",
    description="API para chatbot inteligente usando LangGraph, Groq e RAG",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None
)

# Configura CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especificar origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclui routers
app.include_router(chat.router)


# Configura Scalar UI para documentação
@app.get("/docs", include_in_schema=False)
async def scalar_html():
    """Retorna a documentação Scalar."""
    return get_scalar_api_reference(
        openapi_url="/openapi.json",
        title="LangGraph Chatbot API - Documentação",
        scalar_theme="""
/* Custom Purple Theme for LangGraph Chatbot */
.light-mode {
  --scalar-color-1: #2a2f45;
  --scalar-color-2: #757575;
  --scalar-color-3: #8e8e8e;
  --scalar-color-accent: #8b5cf6;

  --scalar-background-1: #fff;
  --scalar-background-2: #fcfcfc;
  --scalar-background-3: #f8f8f8;
  --scalar-background-accent: #f5f3ff;

  --scalar-border-color: rgba(0, 0, 0, 0.1);
}

.dark-mode {
  --scalar-color-1: rgba(255, 255, 255, 0.9);
  --scalar-color-2: rgba(255, 255, 255, 0.62);
  --scalar-color-3: rgba(255, 255, 255, 0.44);
  --scalar-color-accent: #a78bfa;

  --scalar-background-1: #1f2129;
  --scalar-background-2: #282a35;
  --scalar-background-3: #30323d;
  --scalar-background-accent: #3b3054;

  --scalar-border-color: rgba(255, 255, 255, 0.1);
}
        """,
        dark_mode=True,
        hide_models=False
    )


@app.get("/")
async def root():
    """Endpoint raiz."""
    return {
        "message": "LangGraph Chatbot API",
        "version": "1.0.0",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "development"
    )
