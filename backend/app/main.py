"""Aplicação FastAPI principal."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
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
    lifespan=lifespan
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


# Configura Scalar UI para documentação via CDN
@app.get("/docs", include_in_schema=False, response_class=HTMLResponse)
async def scalar_html(request: Request):
    """Retorna a documentação Scalar."""
    openapi_url = str(request.base_url).rstrip("/")
    
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>LangGraph Chatbot API - Documentação</title>
    <link rel="stylesheet" type="text/css" href="https://cdn.jsdelivr.net/npm/scalar-api-reference@latest/dist/scalar.css">
    <script src="https://cdn.jsdelivr.net/npm/scalar-api-reference@latest/dist/scalar.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 0;
        }}
    </style>
</head>
<body>
    <scalar-api-reference
        config={{
            spec: {{
                url: '{openapi_url}/openapi.json'
            }},
            theme: 'purple',
            hideModels: false,
            defaultHttpClient: {{
                targetKey: 'javascript',
                clientKey: 'fetch'
            }}
        }}
    ></scalar-api-reference>
</body>
</html>
"""
    return HTMLResponse(content=html_content)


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
