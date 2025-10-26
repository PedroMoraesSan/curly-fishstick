"""Vectorstore para armazenamento e busca de embeddings."""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class VectorStore:
    """Gerenciador de vectorstore usando ChromaDB."""
    
    def __init__(self, persist_directory: str, collection_name: str = "documents"):
        """
        Inicializa o vectorstore.
        
        Args:
            persist_directory: Diretório para persistir dados
            collection_name: Nome da coleção de documentos
        """
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        self.collection_name = collection_name
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        logger.info(f"VectorStore inicializado com coleção: {collection_name}")
    
    def add_documents(
        self, 
        texts: List[str], 
        embeddings: List[List[float]],
        metadatas: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Adiciona documentos ao vectorstore.
        
        Args:
            texts: Lista de textos dos documentos
            embeddings: Lista de embeddings dos documentos
            metadatas: Lista de metadados dos documentos
        
        Returns:
            Lista de IDs dos documentos adicionados
        """
        try:
            # Gera IDs únicos
            doc_ids = [f"doc_{i}" for i in range(len(texts))]
            
            self.collection.add(
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=doc_ids
            )
            
            logger.info(f"Adicionados {len(texts)} documentos ao vectorstore")
            return doc_ids
            
        except Exception as e:
            logger.error(f"Erro ao adicionar documentos: {e}")
            raise
    
    def similarity_search(
        self, 
        query_embedding: List[float], 
        n_results: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Busca documentos similares.
        
        Args:
            query_embedding: Embedding da query
            n_results: Número de resultados desejados
        
        Returns:
            Lista de documentos com metadados
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            
            documents = []
            for i in range(len(results['documents'][0])):
                documents.append({
                    "content": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i] if 'distances' in results else None,
                    "id": results['ids'][0][i]
                })
            
            logger.info(f"Encontrados {len(documents)} documentos similares")
            return documents
            
        except Exception as e:
            logger.error(f"Erro na busca por similaridade: {e}")
            raise
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas da coleção."""
        count = self.collection.count()
        return {
            "collection_name": self.collection_name,
            "document_count": count
        }
    
    def delete_collection(self):
        """Deleta a coleção atual."""
        self.client.delete_collection(name=self.collection_name)
        logger.info(f"Coleção {self.collection_name} deletada")
