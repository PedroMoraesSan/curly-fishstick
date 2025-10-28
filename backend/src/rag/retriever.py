"""
Coordenador de recuperação de documentos com re-ranking.
"""

from typing import Any

from src.config import get_settings
from src.rag.vectorstore import get_vectorstore
from src.utils.logger import get_logger

logger = get_logger(__name__)


class DocumentRetriever:
    """Coordenador de busca e recuperação de documentos."""

    def __init__(
        self,
        vectorstore: Any | None = None,
        top_k: int | None = None,
    ):
        """
        Inicializa o retriever.

        Args:
            vectorstore: Instância do vector store (usa singleton se None).
            top_k: Número de documentos a recuperar (usa settings se None).
        """
        settings = get_settings()

        self.vectorstore = vectorstore or get_vectorstore()
        self.top_k = top_k or settings.rag_top_k

        logger.info(
            "DocumentRetriever inicializado",
            extra={"top_k": self.top_k},
        )

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        filter_metadata: dict[str, Any] | None = None,
        with_scores: bool = False,
    ) -> list[dict[str, Any]]:
        """
        Recupera documentos relevantes para a query.

        Args:
            query: Texto da query.
            top_k: Número de documentos (usa self.top_k se None).
            filter_metadata: Filtros de metadata.
            with_scores: Se deve incluir scores de similaridade.

        Returns:
            Lista de documentos formatados.
        """
        k = top_k or self.top_k

        try:
            logger.info(
                "Recuperando documentos",
                extra={
                    "query_length": len(query),
                    "k": k,
                    "with_scores": with_scores,
                },
            )

            if with_scores:
                results_with_scores = self.vectorstore.similarity_search_with_score(
                    query=query,
                    k=k,
                    filter=filter_metadata,
                )

                # Formata com scores
                documents = []
                for doc, score in results_with_scores:
                    documents.append(
                        {
                            **doc,
                            "similarity_score": float(score),
                        }
                    )

            else:
                documents = self.vectorstore.similarity_search(
                    query=query,
                    k=k,
                    filter=filter_metadata,
                )

            logger.info(
                "Documentos recuperados com sucesso",
                extra={"num_documents": len(documents)},
            )

            return documents

        except Exception as e:
            logger.error(
                f"Erro ao recuperar documentos: {str(e)}",
                extra={"error": str(e)},
            )
            raise

    def retrieve_and_rerank(
        self,
        query: str,
        top_k: int | None = None,
        rerank_top_n: int | None = None,
        filter_metadata: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Recupera documentos com re-ranking simples baseado em scores.

        Args:
            query: Texto da query.
            top_k: Número inicial de documentos a recuperar.
            rerank_top_n: Número final de documentos após re-ranking.
            filter_metadata: Filtros de metadata.

        Returns:
            Lista de documentos re-ranked.
        """
        k = top_k or self.top_k * 2  # Busca mais documentos para re-ranking
        n = rerank_top_n or self.top_k

        try:
            logger.info(
                "Recuperando documentos com re-ranking",
                extra={"initial_k": k, "final_n": n},
            )

            # Busca com scores
            documents = self.retrieve(
                query=query,
                top_k=k,
                filter_metadata=filter_metadata,
                with_scores=True,
            )

            # Re-ranking simples: ordena por score e pega top N
            # (ChromaDB já retorna ordenado, mas fazemos explicitamente)
            reranked = sorted(
                documents,
                key=lambda x: x.get("similarity_score", 0),
                reverse=False,  # Scores menores = mais similar no ChromaDB
            )[:n]

            logger.info(
                "Re-ranking concluído",
                extra={"num_final_documents": len(reranked)},
            )

            return reranked

        except Exception as e:
            logger.error(
                f"Erro no re-ranking: {str(e)}",
                extra={"error": str(e)},
            )
            raise

    def format_documents_for_prompt(
        self,
        documents: list[dict[str, Any]],
    ) -> str:
        """
        Formata documentos para incluir em prompt do LLM.

        Args:
            documents: Lista de documentos.

        Returns:
            String formatada.
        """
        if not documents:
            return "Nenhum documento relevante encontrado."

        formatted = []
        for i, doc in enumerate(documents, 1):
            content = doc.get("content", "")
            metadata = doc.get("metadata", {})
            source = metadata.get("source", "Unknown")

            doc_str = f"[Documento {i}]\nFonte: {source}\n{content}"

            # Adiciona score se disponível
            if "similarity_score" in doc:
                score = doc["similarity_score"]
                doc_str = f"{doc_str}\n(Relevância: {score:.4f})"

            formatted.append(doc_str)

        return "\n\n---\n\n".join(formatted)

    def search_by_metadata(
        self,
        filter_metadata: dict[str, Any],
        top_k: int | None = None,
    ) -> list[dict[str, Any]]:
        """
        Busca documentos apenas por metadata (sem query textual).

        Args:
            filter_metadata: Filtros de metadata.
            top_k: Número de documentos.

        Returns:
            Lista de documentos.
        """
        # Para buscar apenas por metadata, usamos uma query vazia
        # e confiamos apenas nos filtros
        k = top_k or self.top_k

        try:
            logger.info(
                "Buscando por metadata",
                extra={"filters": filter_metadata, "k": k},
            )

            documents = self.vectorstore.similarity_search(
                query="",  # Query vazia
                k=k,
                filter=filter_metadata,
            )

            logger.info(
                "Busca por metadata concluída",
                extra={"num_documents": len(documents)},
            )

            return documents

        except Exception as e:
            logger.error(
                f"Erro na busca por metadata: {str(e)}",
                extra={"error": str(e)},
            )
            raise

