"""Gerenciamento de embeddings para RAG."""
from sentence_transformers import SentenceTransformer
from typing import List
import logging

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """Modelo de embeddings para vetorização de documentos."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Inicializa o modelo de embeddings.
        
        Args:
            model_name: Nome do modelo sentence-transformers
        """
        logger.info(f"Carregando modelo de embeddings: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.model_name = model_name
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Gera embeddings para uma lista de documentos.
        
        Args:
            texts: Lista de textos para vetorizar
        
        Returns:
            Lista de vetores de embeddings
        """
        try:
            embeddings = self.model.encode(texts, show_progress_bar=False)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Erro ao gerar embeddings: {e}")
            raise
    
    def embed_query(self, query: str) -> List[float]:
        """
        Gera embedding para uma query de busca.
        
        Args:
            query: Texto da query
        
        Returns:
            Vetor de embedding
        """
        try:
            embedding = self.model.encode([query], show_progress_bar=False)[0]
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Erro ao gerar embedding da query: {e}")
            raise
