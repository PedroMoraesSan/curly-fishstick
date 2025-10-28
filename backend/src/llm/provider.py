"""
Provider de LLM usando Groq API.
"""

import time
from functools import lru_cache
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_groq import ChatGroq

from src.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class GroqLLM:
    """Wrapper para o LLM Groq com funcionalidades extras."""

    def __init__(
        self,
        api_key: str,
        model_name: str,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        streaming: bool = False,
    ):
        """
        Inicializa o Groq LLM.

        Args:
            api_key: Groq API key.
            model_name: Nome do modelo (ex: llama-3.3-70b-versatile).
            temperature: Temperatura para geração (0-2).
            max_tokens: Máximo de tokens na resposta.
            streaming: Se deve usar streaming.
        """
        self.api_key = api_key
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.streaming = streaming

        self._llm: BaseChatModel | None = None
        logger.info(
            f"GroqLLM inicializado",
            extra={
                "model": model_name,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
        )

    @property
    def llm(self) -> BaseChatModel:
        """
        Retorna a instância do LLM (lazy loading).

        Returns:
            Instância do ChatGroq.
        """
        if self._llm is None:
            self._llm = ChatGroq(
                api_key=self.api_key,
                model=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                streaming=self.streaming,
            )
            logger.debug("Instância ChatGroq criada")
        return self._llm

    async def ainvoke(
        self,
        messages: list[dict[str, str]],
        max_retries: int = 3,
        initial_delay: float = 1.0,
    ) -> str:
        """
        Invoca o LLM de forma assíncrona com retry exponencial.

        Args:
            messages: Lista de mensagens do chat.
            max_retries: Número máximo de tentativas.
            initial_delay: Delay inicial entre tentativas (segundos).

        Returns:
            Resposta do LLM.

        Raises:
            Exception: Se todas as tentativas falharem.
        """
        delay = initial_delay

        for attempt in range(max_retries):
            try:
                logger.debug(
                    f"Invocando LLM (tentativa {attempt + 1}/{max_retries})",
                    extra={"messages_count": len(messages)},
                )

                start_time = time.time()
                response = await self.llm.ainvoke(messages)
                elapsed = time.time() - start_time

                logger.info(
                    "LLM respondeu com sucesso",
                    extra={
                        "elapsed_seconds": round(elapsed, 2),
                        "attempt": attempt + 1,
                    },
                )

                return response.content

            except Exception as e:
                logger.warning(
                    f"Erro ao invocar LLM: {str(e)}",
                    extra={"attempt": attempt + 1, "error": str(e)},
                )

                if attempt < max_retries - 1:
                    logger.info(f"Aguardando {delay}s antes de tentar novamente...")
                    time.sleep(delay)
                    delay *= 2  # Backoff exponencial
                else:
                    logger.error(
                        "Todas as tentativas de invocar LLM falharam",
                        extra={"total_attempts": max_retries},
                    )
                    raise

        raise RuntimeError("Falha ao invocar LLM após múltiplas tentativas")

    def invoke(
        self,
        messages: list[dict[str, str]],
        max_retries: int = 3,
        initial_delay: float = 1.0,
    ) -> str:
        """
        Invoca o LLM de forma síncrona com retry exponencial.

        Args:
            messages: Lista de mensagens do chat.
            max_retries: Número máximo de tentativas.
            initial_delay: Delay inicial entre tentativas (segundos).

        Returns:
            Resposta do LLM.

        Raises:
            Exception: Se todas as tentativas falharem.
        """
        delay = initial_delay

        for attempt in range(max_retries):
            try:
                logger.debug(
                    f"Invocando LLM (tentativa {attempt + 1}/{max_retries})",
                    extra={"messages_count": len(messages)},
                )

                start_time = time.time()
                response = self.llm.invoke(messages)
                elapsed = time.time() - start_time

                logger.info(
                    "LLM respondeu com sucesso",
                    extra={
                        "elapsed_seconds": round(elapsed, 2),
                        "attempt": attempt + 1,
                    },
                )

                return response.content

            except Exception as e:
                logger.warning(
                    f"Erro ao invocar LLM: {str(e)}",
                    extra={"attempt": attempt + 1, "error": str(e)},
                )

                if attempt < max_retries - 1:
                    logger.info(f"Aguardando {delay}s antes de tentar novamente...")
                    time.sleep(delay)
                    delay *= 2  # Backoff exponencial
                else:
                    logger.error(
                        "Todas as tentativas de invocar LLM falharam",
                        extra={"total_attempts": max_retries},
                    )
                    raise

        raise RuntimeError("Falha ao invocar LLM após múltiplas tentativas")

    def count_tokens(self, text: str) -> int:
        """
        Estima o número de tokens em um texto.

        Args:
            text: Texto para contar tokens.

        Returns:
            Número estimado de tokens.
        """
        # Estimativa simples: ~4 caracteres por token
        return len(text) // 4


@lru_cache
def get_llm(streaming: bool = False) -> GroqLLM:
    """
    Retorna uma instância singleton do GroqLLM.

    Args:
        streaming: Se deve usar streaming.

    Returns:
        Instância configurada do GroqLLM.
    """
    settings = get_settings()

    return GroqLLM(
        api_key=settings.groq_api_key,
        model_name=settings.model_name,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        streaming=streaming,
    )

