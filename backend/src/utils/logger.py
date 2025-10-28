"""
Sistema de logging estruturado com suporte a JSON.
"""

import contextvars
import logging
import sys
from datetime import datetime
from typing import Any

from src.config import get_settings


# Context var para request ID
request_id_ctx: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "request_id", default=None
)


class StructuredFormatter(logging.Formatter):
    """Formatter que gera logs estruturados em JSON."""

    def format(self, record: logging.LogRecord) -> str:
        """Formata o log record como JSON estruturado."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Adiciona request_id se disponível
        request_id = request_id_ctx.get()
        if request_id:
            log_data["request_id"] = request_id

        # Adiciona informações de exceção se houver
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        # Adiciona campos extras
        if hasattr(record, "extra_data"):
            log_data["extra"] = record.extra_data

        # Formato simplificado para desenvolvimento, JSON para produção
        settings = get_settings()
        if settings.is_development:
            return self._format_dev(log_data)
        else:
            import json

            return json.dumps(log_data, ensure_ascii=False)

    def _format_dev(self, log_data: dict[str, Any]) -> str:
        """Formato legível para desenvolvimento."""
        timestamp = log_data["timestamp"]
        level = log_data["level"]
        logger = log_data["logger"]
        message = log_data["message"]
        location = f"{log_data['module']}.{log_data['function']}:{log_data['line']}"

        base = f"{timestamp} | {level:8} | {logger:20} | {message}"

        if "request_id" in log_data:
            base += f" | req_id={log_data['request_id']}"

        base += f" ({location})"

        if "exception" in log_data:
            base += f"\n{log_data['exception']}"

        return base


class StructuredLogger(logging.LoggerAdapter):
    """Logger adapter que adiciona contexto estruturado."""

    def process(
        self, msg: str, kwargs: dict[str, Any]
    ) -> tuple[str, dict[str, Any]]:
        """Processa a mensagem adicionando contexto."""
        extra = kwargs.get("extra", {})

        # Adiciona request_id do contexto
        request_id = request_id_ctx.get()
        if request_id:
            extra["request_id"] = request_id

        kwargs["extra"] = extra
        return msg, kwargs

    def with_context(self, **context: Any) -> "StructuredLogger":
        """Cria um novo logger com contexto adicional."""
        new_extra = {**self.extra, **context}
        return StructuredLogger(self.logger, new_extra)


def setup_logger(name: str | None = None) -> logging.Logger:
    """
    Configura e retorna um logger estruturado.

    Args:
        name: Nome do logger. Se None, usa o logger root.

    Returns:
        Logger configurado.
    """
    settings = get_settings()

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, settings.log_level))

    # Remove handlers existentes para evitar duplicação
    logger.handlers.clear()

    # Handler para stdout
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredFormatter())
    logger.addHandler(handler)

    # Evita propagação para o root logger
    logger.propagate = False

    return logger


def get_logger(name: str) -> StructuredLogger:
    """
    Obtém um logger estruturado.

    Args:
        name: Nome do logger (geralmente __name__ do módulo).

    Returns:
        StructuredLogger configurado.
    """
    logger = setup_logger(name)
    return StructuredLogger(logger, {})


def set_request_id(request_id: str) -> None:
    """
    Define o request ID no contexto atual.

    Args:
        request_id: ID único da requisição.
    """
    request_id_ctx.set(request_id)


def clear_request_id() -> None:
    """Limpa o request ID do contexto atual."""
    request_id_ctx.set(None)

