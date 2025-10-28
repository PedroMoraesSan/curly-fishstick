"""Camada de API REST com FastAPI."""

from .routes import router
from .schemas import ChatRequest, ChatResponse, HealthResponse

__all__ = ["router", "ChatRequest", "ChatResponse", "HealthResponse"]

