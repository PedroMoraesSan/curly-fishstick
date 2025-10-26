"""Retriever para busca de documentos relevantes."""
from typing import List, Dict, Any
from .embeddings import EmbeddingModel
from .vectorstore import VectorStore
import logging

logger = logging.getLogger(__name__)


class DocumentRetriever:
    """Retriever para busca de documentos no RAG."""
    
    def __init__(self, embedding_model: EmbeddingModel, vectorstore: VectorStore):
        """
        Inicializa o retriever.
        
        Args:
            embedding_model: Modelo de embeddings
            vectorstore: Vectorstore para armazenamento
        """
        self.embedding_model = embedding_model
        self.vectorstore = vectorstore
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Busca documentos relevantes para uma query.
        
        Args:
            query: Query de busca
            top_k: Número de documentos a retornar
        
        Returns:
            Lista de documentos relevantes
        """
        try:
            # Gera embedding da query
            query_embedding = self.embedding_model.embed_query(query)
            
            # Busca no vectorstore
            results = self.vectorstore.similarity_search(
                query_embedding, 
                n_results=top_k
            )
            
            logger.info(f"Retrieved {len(results)} documents for query: {query[:50]}...")
            return results
            
        except Exception as e:
            logger.error(f"Erro ao recuperar documentos: {e}")
            return []
