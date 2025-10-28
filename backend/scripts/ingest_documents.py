#!/usr/bin/env python3
"""
Script para ingestão em lote de documentos no vector store.

Uso:
    python scripts/ingest_documents.py /caminho/para/documentos
"""

import asyncio
import sys
from pathlib import Path

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag import DocumentLoader, get_vectorstore
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def ingest_document(file_path: Path, vectorstore: any, loader: DocumentLoader) -> int:
    """
    Ingere um documento no vector store.

    Args:
        file_path: Caminho do arquivo.
        vectorstore: Instância do vector store.
        loader: Instância do document loader.

    Returns:
        Número de chunks criados.
    """
    try:
        logger.info(f"Processando: {file_path}")

        # Carrega e processa documento
        docs = loader.load_file(file_path)

        # Adiciona ao vector store
        texts = [doc["content"] for doc in docs]
        metadatas = [doc["metadata"] for doc in docs]

        vectorstore.add_documents(texts=texts, metadatas=metadatas)

        logger.info(f"✅ {file_path.name}: {len(docs)} chunks")
        return len(docs)

    except Exception as e:
        logger.error(f"❌ Erro em {file_path.name}: {str(e)}")
        return 0


async def ingest_directory(directory: Path) -> None:
    """
    Ingere todos os documentos de um diretório.

    Args:
        directory: Diretório com documentos.
    """
    if not directory.exists():
        logger.error(f"Diretório não encontrado: {directory}")
        return

    # Inicializa componentes
    vectorstore = get_vectorstore()
    loader = DocumentLoader()

    # Lista arquivos suportados
    supported_extensions = [".pdf", ".txt", ".md", ".markdown"]
    files = [
        f
        for f in directory.rglob("*")
        if f.is_file() and f.suffix.lower() in supported_extensions
    ]

    if not files:
        logger.warning(f"Nenhum arquivo suportado encontrado em {directory}")
        return

    logger.info(f"Encontrados {len(files)} arquivos para processar")

    # Processa arquivos
    total_chunks = 0
    for file_path in files:
        chunks = await ingest_document(file_path, vectorstore, loader)
        total_chunks += chunks

    # Estatísticas finais
    stats = vectorstore.get_stats()
    logger.info("=" * 60)
    logger.info(f"✨ Ingestão concluída!")
    logger.info(f"📄 Arquivos processados: {len(files)}")
    logger.info(f"📦 Total de chunks: {total_chunks}")
    logger.info(f"💾 Documentos no vector store: {stats['document_count']}")
    logger.info("=" * 60)


def main():
    """Função principal."""
    if len(sys.argv) < 2:
        print("Uso: python scripts/ingest_documents.py /caminho/para/documentos")
        sys.exit(1)

    directory = Path(sys.argv[1])

    # Executa ingestão
    asyncio.run(ingest_directory(directory))


if __name__ == "__main__":
    main()

