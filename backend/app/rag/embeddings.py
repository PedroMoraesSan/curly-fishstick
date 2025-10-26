"""Gerenciamento de embeddings para RAG."""
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

# Lazy loading do SentenceTransformer
_sentence_transformer = None


def get_model():
    """Obtém ou cria o modelo de embeddings (lazy loading)."""
    global _sentence_transformer
    
    if _sentence_transformer is None:
        logger.info("Carregando modelo de embeddings...")
        from sentence_transformers import SentenceTransformer
        _sentence_transformer = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("Modelo de embeddings carregado")
    
    return _sentence_transformer


class EmbeddingModel:
    """Modelo de embeddings para vetorização de documentos."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Inicializa o modelo de embeddings.
        
        Args:
            model_name: Nome do modelo sentence-transformers
        """
        self.model_name = model_name
    
    def _get_model(self):
        """Obtém o modelo (lazy loading)."""
        return get_model()
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Gera embeddings para uma lista de documentos.
        
        Args:
            texts: Lista de textos para vetorizar
        
        Returns:
            Lista de vetores de embeddings
        """
        try:
            model = self._get_model()
            embeddings = model.encode(texts, show_progress_bar=False)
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
            model = self._get_model()
            embedding = model.encode([query], show_progress_bar=False)[0]
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Erro ao gerar embedding da query: {e}")
            raise
