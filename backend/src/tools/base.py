"""
Classe base abstrata para ferramentas.
"""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ToolInput(BaseModel):
    """Schema base para input de ferramentas."""

    pass


class BaseTool(ABC):
    """Classe base abstrata para todas as ferramentas."""

    def __init__(self) -> None:
        """Inicializa a ferramenta."""
        self.logger = get_logger(self.__class__.__name__)

    @property
    @abstractmethod
    def name(self) -> str:
        """Nome da ferramenta."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Descrição da ferramenta."""
        pass

    @property
    @abstractmethod
    def parameters_schema(self) -> type[BaseModel]:
        """Schema Pydantic dos parâmetros."""
        pass

    @abstractmethod
    def _run(self, **kwargs: Any) -> dict[str, Any]:
        """
        Executa a ferramenta de forma síncrona.

        Args:
            **kwargs: Parâmetros da ferramenta.

        Returns:
            Resultado da execução.
        """
        pass

    @abstractmethod
    async def _arun(self, **kwargs: Any) -> dict[str, Any]:
        """
        Executa a ferramenta de forma assíncrona.

        Args:
            **kwargs: Parâmetros da ferramenta.

        Returns:
            Resultado da execução.
        """
        pass

    def validate_input(self, **kwargs: Any) -> BaseModel:
        """
        Valida os inputs usando Pydantic.

        Args:
            **kwargs: Parâmetros a validar.

        Returns:
            Modelo validado.

        Raises:
            ValidationError: Se validação falhar.
        """
        return self.parameters_schema(**kwargs)

    def run(self, **kwargs: Any) -> dict[str, Any]:
        """
        Executa a ferramenta com validação (síncrono).

        Args:
            **kwargs: Parâmetros da ferramenta.

        Returns:
            Resultado da execução.
        """
        try:
            self.logger.info(f"Executando {self.name}", extra={"params": kwargs})

            # Valida input
            validated = self.validate_input(**kwargs)

            # Executa
            result = self._run(**validated.model_dump())

            self.logger.info(f"{self.name} executado com sucesso")
            return result

        except Exception as e:
            self.logger.error(
                f"Erro ao executar {self.name}: {str(e)}",
                extra={"error": str(e)},
            )
            return {
                "success": False,
                "error": str(e),
                "tool": self.name,
            }

    async def arun(self, **kwargs: Any) -> dict[str, Any]:
        """
        Executa a ferramenta com validação (assíncrono).

        Args:
            **kwargs: Parâmetros da ferramenta.

        Returns:
            Resultado da execução.
        """
        try:
            self.logger.info(f"Executando {self.name} (async)", extra={"params": kwargs})

            # Valida input
            validated = self.validate_input(**kwargs)

            # Executa
            result = await self._arun(**validated.model_dump())

            self.logger.info(f"{self.name} executado com sucesso")
            return result

        except Exception as e:
            self.logger.error(
                f"Erro ao executar {self.name}: {str(e)}",
                extra={"error": str(e)},
            )
            return {
                "success": False,
                "error": str(e),
                "tool": self.name,
            }

