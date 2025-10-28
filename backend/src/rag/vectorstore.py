"""
Gerenciamento do vector store usando ChromaDB.
"""

from functools import lru_cache
from typing import Any

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_chroma import Chroma

from src.config import get_settings
from src.rag.embeddings import get_embeddings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ChromaVectorStore:
    """Gerenciador do ChromaDB vector store."""

    def __init__(
        self,
        persist_directory: str,
        collection_name: str,
        embedding_function: Any,
    ):
        """
        Inicializa o ChromaDB vector store.

        Args:
            persist_directory: Diretório para persistência.
            collection_name: Nome da coleção.
            embedding_function: Função de embedding.
        """
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        self.embedding_function = embedding_function

        # Configuração do ChromaDB
        self._client: chromadb.ClientAPI | None = None
        self._vectorstore: Chroma | None = None

        logger.info(
            "ChromaVectorStore inicializado",
            extra={
                "persist_dir": persist_directory,
                "collection": collection_name,
            },
        )

    @property
    def client(self) -> chromadb.ClientAPI:
        """
        Retorna o cliente ChromaDB (lazy loading).

        Returns:
            Cliente ChromaDB.
        """
        if self._client is None:
            self._client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=ChromaSettings(
                    anonymized_telemetry=False,
                    allow_reset=True,
                ),
            )
            logger.debug("Cliente ChromaDB criado")
        return self._client

    @property
    def vectorstore(self) -> Chroma:
        """
        Retorna o vector store (lazy loading).

        Returns:
            Instância do Chroma.
        """
        if self._vectorstore is None:
            self._vectorstore = Chroma(
                client=self.client,
                collection_name=self.collection_name,
                embedding_function=self.embedding_function.embeddings,
            )
            logger.debug("Vector store criado")
        return self._vectorstore

    def add_documents(
        self,
        texts: list[str],
        metadatas: list[dict[str, Any]] | None = None,
        ids: list[str] | None = None,
    ) -> list[str]:
        """
        Adiciona documentos ao vector store.

        Args:
            texts: Lista de textos dos documentos.
            metadatas: Lista de metadados (opcional).
            ids: Lista de IDs (opcional, serão gerados se não fornecidos).

        Returns:
            Lista de IDs dos documentos adicionados.
        """
        try:
            logger.info(
                "Adicionando documentos ao vector store",
                extra={"num_documents": len(texts)},
            )

            # Adiciona documentos
            doc_ids = self.vectorstore.add_texts(
                texts=texts,
                metadatas=metadatas,
                ids=ids,
            )

            logger.info(
                "Documentos adicionados com sucesso",
                extra={"num_added": len(doc_ids)},
            )

            return doc_ids

        except Exception as e:
            logger.error(
                f"Erro ao adicionar documentos: {str(e)}",
                extra={"error": str(e)},
            )
            raise

    def similarity_search(
        self,
        query: str,
        k: int = 4,
        filter: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Busca documentos similares à query.

        Args:
            query: Texto da query.
            k: Número de documentos a retornar.
            filter: Filtros de metadata (opcional).

        Returns:
            Lista de documentos com content e metadata.
        """
        try:
            logger.debug(
                "Realizando busca por similaridade",
                extra={"query_length": len(query), "k": k},
            )

            # Busca documentos similares
            docs = self.vectorstore.similarity_search(
                query=query,
                k=k,
                filter=filter,
            )

            # Formata resultados
            results = []
            for doc in docs:
                results.append(
                    {
                        "content": doc.page_content,
                        "metadata": doc.metadata,
                    }
                )

            logger.info(
                "Busca por similaridade concluída",
                extra={"num_results": len(results)},
            )

            return results

        except Exception as e:
            logger.error(
                f"Erro na busca por similaridade: {str(e)}",
                extra={"error": str(e)},
            )
            raise

    def similarity_search_with_score(
        self,
        query: str,
        k: int = 4,
        filter: dict[str, Any] | None = None,
    ) -> list[tuple[dict[str, Any], float]]:
        """
        Busca documentos similares com scores de similaridade.

        Args:
            query: Texto da query.
            k: Número de documentos a retornar.
            filter: Filtros de metadata (opcional).

        Returns:
            Lista de tuplas (documento, score).
        """
        try:
            logger.debug(
                "Realizando busca por similaridade com scores",
                extra={"query_length": len(query), "k": k},
            )

            # Busca com scores
            docs_with_scores = self.vectorstore.similarity_search_with_score(
                query=query,
                k=k,
                filter=filter,
            )

            # Formata resultados
            results = []
            for doc, score in docs_with_scores:
                results.append(
                    (
                        {
                            "content": doc.page_content,
                            "metadata": doc.metadata,
                        },
                        score,
                    )
                )

            logger.info(
                "Busca com scores concluída",
                extra={"num_results": len(results)},
            )

            return results

        except Exception as e:
            logger.error(
                f"Erro na busca com scores: {str(e)}",
                extra={"error": str(e)},
            )
            raise

    def delete_collection(self) -> None:
        """Deleta a coleção (remove todos os documentos)."""
        try:
            logger.warning("Deletando coleção", extra={"collection": self.collection_name})
            self.client.delete_collection(name=self.collection_name)
            self._vectorstore = None  # Reset do vectorstore
            logger.info("Coleção deletada com sucesso")

        except Exception as e:
            logger.error(
                f"Erro ao deletar coleção: {str(e)}",
                extra={"error": str(e)},
            )
            raise

    def get_stats(self) -> dict[str, Any]:
        """
        Retorna estatísticas do vector store.

        Returns:
            Dicionário com estatísticas.
        """
        try:
            collection = self.client.get_collection(name=self.collection_name)
            count = collection.count()

            stats = {
                "collection_name": self.collection_name,
                "document_count": count,
                "persist_directory": self.persist_directory,
            }

            logger.debug("Estatísticas obtidas", extra=stats)
            return stats

        except Exception as e:
            logger.error(
                f"Erro ao obter estatísticas: {str(e)}",
                extra={"error": str(e)},
            )
            return {
                "collection_name": self.collection_name,
                "document_count": 0,
                "persist_directory": self.persist_directory,
                "error": str(e),
            }


@lru_cache
def get_vectorstore() -> ChromaVectorStore:
    """
    Retorna uma instância singleton do ChromaVectorStore.

    Returns:
        Instância configurada do ChromaVectorStore.
    """
    settings = get_settings()
    embeddings = get_embeddings()

    return ChromaVectorStore(
        persist_directory=settings.chroma_persist_dir,
        collection_name=settings.chroma_collection_name,
        embedding_function=embeddings,
    )

