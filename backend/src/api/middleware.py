"""
Middlewares da API.
"""

import time
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from src.utils.helpers import generate_request_id
from src.utils.logger import clear_request_id, get_logger, set_request_id

logger = get_logger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware para logging de requisições."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Processa requisição e adiciona logging.

        Args:
            request: Requisição HTTP.
            call_next: Próximo handler.

        Returns:
            Response HTTP.
        """
        # Gera request ID
        request_id = generate_request_id()
        set_request_id(request_id)

        # Log da requisição
        logger.info(
            f"Requisição: {request.method} {request.url.path}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "client_ip": request.client.host if request.client else "unknown",
            },
        )

        # Marca tempo de início
        start_time = time.time()

        try:
            # Processa requisição
            response = await call_next(request)

            # Calcula duração
            duration = time.time() - start_time

            # Log da resposta
            logger.info(
                f"Resposta: {response.status_code}",
                extra={
                    "status_code": response.status_code,
                    "duration_ms": round(duration * 1000, 2),
                },
            )

            # Adiciona headers
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = str(duration)

            return response

        except Exception as e:
            # Log de erro
            duration = time.time() - start_time
            logger.error(
                f"Erro na requisição: {str(e)}",
                extra={
                    "error": str(e),
                    "duration_ms": round(duration * 1000, 2),
                },
            )
            raise

        finally:
            # Limpa request ID do contexto
            clear_request_id()


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """Middleware para tratamento de erros."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Processa requisição com tratamento de erros.

        Args:
            request: Requisição HTTP.
            call_next: Próximo handler.

        Returns:
            Response HTTP.
        """
        try:
            return await call_next(request)

        except Exception as e:
            logger.error(
                f"Erro não tratado: {str(e)}",
                extra={"error": str(e), "path": request.url.path},
            )

            # Retorna resposta de erro genérica
            return Response(
                content='{"detail": "Internal server error"}',
                status_code=500,
                media_type="application/json",
            )

