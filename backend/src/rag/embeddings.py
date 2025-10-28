"""
Gerenciamento de embeddings usando Cohere.
"""

from functools import lru_cache
from typing import Any

from langchain_cohere import CohereEmbeddings as LangChainCohereEmbeddings

from src.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CohereEmbeddings:
    """Wrapper para embeddings Cohere com cache e funcionalidades extras."""

    def __init__(
        self,
        api_key: str,
        model: str = "embed-multilingual-v3.0",
    ):
        """
        Inicializa o embedding model Cohere.

        Args:
            api_key: Cohere API key.
            model: Nome do modelo de embedding.
        """
        self.api_key = api_key
        self.model = model
        self._embeddings: LangChainCohereEmbeddings | None = None
        self._cache: dict[str, list[float]] = {}

        logger.info(
            "CohereEmbeddings inicializado",
            extra={"model": model},
        )

    @property
    def embeddings(self) -> LangChainCohereEmbeddings:
        """
        Retorna a instância do embedding model (lazy loading).

        Returns:
            Instância do CohereEmbeddings.
        """
        if self._embeddings is None:
            self._embeddings = LangChainCohereEmbeddings(
                cohere_api_key=self.api_key,
                model=self.model,
            )
            logger.debug("Instância CohereEmbeddings criada")
        return self._embeddings

    async def aembed_query(self, text: str, use_cache: bool = True) -> list[float]:
        """
        Gera embedding para uma query de forma assíncrona.

        Args:
            text: Texto da query.
            use_cache: Se deve usar cache.

        Returns:
            Lista de floats representando o embedding.
        """
        if use_cache and text in self._cache:
            logger.debug("Embedding recuperado do cache", extra={"text_length": len(text)})
            return self._cache[text]

        try:
            logger.debug("Gerando embedding para query", extra={"text_length": len(text)})
            embedding = await self.embeddings.aembed_query(text)

            if use_cache:
                self._cache[text] = embedding
                logger.debug(
                    "Embedding armazenado no cache",
                    extra={"cache_size": len(self._cache)},
                )

            return embedding

        except Exception as e:
            logger.error(
                f"Erro ao gerar embedding: {str(e)}",
                extra={"error": str(e)},
            )
            raise

    def embed_query(self, text: str, use_cache: bool = True) -> list[float]:
        """
        Gera embedding para uma query de forma síncrona.

        Args:
            text: Texto da query.
            use_cache: Se deve usar cache.

        Returns:
            Lista de floats representando o embedding.
        """
        if use_cache and text in self._cache:
            logger.debug("Embedding recuperado do cache", extra={"text_length": len(text)})
            return self._cache[text]

        try:
            logger.debug("Gerando embedding para query", extra={"text_length": len(text)})
            embedding = self.embeddings.embed_query(text)

            if use_cache:
                self._cache[text] = embedding
                logger.debug(
                    "Embedding armazenado no cache",
                    extra={"cache_size": len(self._cache)},
                )

            return embedding

        except Exception as e:
            logger.error(
                f"Erro ao gerar embedding: {str(e)}",
                extra={"error": str(e)},
            )
            raise

    async def aembed_documents(self, texts: list[str]) -> list[list[float]]:
        """
        Gera embeddings para múltiplos documentos de forma assíncrona.

        Args:
            texts: Lista de textos.

        Returns:
            Lista de embeddings.
        """
        try:
            logger.debug(
                "Gerando embeddings para documentos",
                extra={"num_documents": len(texts)},
            )
            embeddings = await self.embeddings.aembed_documents(texts)
            logger.info(
                "Embeddings de documentos gerados com sucesso",
                extra={"num_embeddings": len(embeddings)},
            )
            return embeddings

        except Exception as e:
            logger.error(
                f"Erro ao gerar embeddings de documentos: {str(e)}",
                extra={"error": str(e)},
            )
            raise

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """
        Gera embeddings para múltiplos documentos de forma síncrona.

        Args:
            texts: Lista de textos.

        Returns:
            Lista de embeddings.
        """
        try:
            logger.debug(
                "Gerando embeddings para documentos",
                extra={"num_documents": len(texts)},
            )
            embeddings = self.embeddings.embed_documents(texts)
            logger.info(
                "Embeddings de documentos gerados com sucesso",
                extra={"num_embeddings": len(embeddings)},
            )
            return embeddings

        except Exception as e:
            logger.error(
                f"Erro ao gerar embeddings de documentos: {str(e)}",
                extra={"error": str(e)},
            )
            raise

    def clear_cache(self) -> None:
        """Limpa o cache de embeddings."""
        cache_size = len(self._cache)
        self._cache.clear()
        logger.info("Cache de embeddings limpo", extra={"items_cleared": cache_size})

    def get_cache_size(self) -> int:
        """Retorna o tamanho do cache."""
        return len(self._cache)


@lru_cache
def get_embeddings() -> CohereEmbeddings:
    """
    Retorna uma instância singleton do CohereEmbeddings.

    Returns:
        Instância configurada do CohereEmbeddings.
    """
    settings = get_settings()

    return CohereEmbeddings(
        api_key=settings.cohere_api_key,
        model=settings.cohere_embedding_model,
    )

