"""
Carregamento e processamento de documentos.
"""

from pathlib import Path
from typing import Any

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredMarkdownLoader

from src.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class DocumentLoader:
    """Carregador de documentos com suporte a múltiplos formatos."""

    def __init__(
        self,
        chunk_size: int | None = None,
        chunk_overlap: int | None = None,
    ):
        """
        Inicializa o document loader.

        Args:
            chunk_size: Tamanho dos chunks (usa settings se None).
            chunk_overlap: Sobreposição entre chunks (usa settings se None).
        """
        settings = get_settings()

        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )

        logger.info(
            "DocumentLoader inicializado",
            extra={
                "chunk_size": self.chunk_size,
                "chunk_overlap": self.chunk_overlap,
            },
        )

    def load_pdf(self, file_path: str | Path) -> list[dict[str, Any]]:
        """
        Carrega e processa um arquivo PDF.

        Args:
            file_path: Caminho para o arquivo PDF.

        Returns:
            Lista de documentos processados.
        """
        try:
            file_path = Path(file_path)
            logger.info(f"Carregando PDF: {file_path}")

            loader = PyPDFLoader(str(file_path))
            documents = loader.load()

            # Split em chunks
            chunks = self.text_splitter.split_documents(documents)

            # Formata documentos
            processed = []
            for i, chunk in enumerate(chunks):
                processed.append(
                    {
                        "content": chunk.page_content,
                        "metadata": {
                            **chunk.metadata,
                            "source": str(file_path),
                            "chunk_index": i,
                            "file_type": "pdf",
                        },
                    }
                )

            logger.info(
                f"PDF processado com sucesso",
                extra={
                    "file": str(file_path),
                    "num_chunks": len(processed),
                },
            )

            return processed

        except Exception as e:
            logger.error(
                f"Erro ao carregar PDF: {str(e)}",
                extra={"file": str(file_path), "error": str(e)},
            )
            raise

    def load_text(self, file_path: str | Path) -> list[dict[str, Any]]:
        """
        Carrega e processa um arquivo de texto.

        Args:
            file_path: Caminho para o arquivo.

        Returns:
            Lista de documentos processados.
        """
        try:
            file_path = Path(file_path)
            logger.info(f"Carregando arquivo de texto: {file_path}")

            loader = TextLoader(str(file_path), encoding="utf-8")
            documents = loader.load()

            # Split em chunks
            chunks = self.text_splitter.split_documents(documents)

            # Formata documentos
            processed = []
            for i, chunk in enumerate(chunks):
                processed.append(
                    {
                        "content": chunk.page_content,
                        "metadata": {
                            **chunk.metadata,
                            "source": str(file_path),
                            "chunk_index": i,
                            "file_type": "text",
                        },
                    }
                )

            logger.info(
                f"Arquivo de texto processado com sucesso",
                extra={
                    "file": str(file_path),
                    "num_chunks": len(processed),
                },
            )

            return processed

        except Exception as e:
            logger.error(
                f"Erro ao carregar texto: {str(e)}",
                extra={"file": str(file_path), "error": str(e)},
            )
            raise

    def load_markdown(self, file_path: str | Path) -> list[dict[str, Any]]:
        """
        Carrega e processa um arquivo Markdown.

        Args:
            file_path: Caminho para o arquivo.

        Returns:
            Lista de documentos processados.
        """
        try:
            file_path = Path(file_path)
            logger.info(f"Carregando Markdown: {file_path}")

            loader = UnstructuredMarkdownLoader(str(file_path))
            documents = loader.load()

            # Split em chunks
            chunks = self.text_splitter.split_documents(documents)

            # Formata documentos
            processed = []
            for i, chunk in enumerate(chunks):
                processed.append(
                    {
                        "content": chunk.page_content,
                        "metadata": {
                            **chunk.metadata,
                            "source": str(file_path),
                            "chunk_index": i,
                            "file_type": "markdown",
                        },
                    }
                )

            logger.info(
                f"Markdown processado com sucesso",
                extra={
                    "file": str(file_path),
                    "num_chunks": len(processed),
                },
            )

            return processed

        except Exception as e:
            logger.error(
                f"Erro ao carregar Markdown: {str(e)}",
                extra={"file": str(file_path), "error": str(e)},
            )
            raise

    def load_file(self, file_path: str | Path) -> list[dict[str, Any]]:
        """
        Carrega arquivo detectando automaticamente o tipo.

        Args:
            file_path: Caminho para o arquivo.

        Returns:
            Lista de documentos processados.

        Raises:
            ValueError: Se o tipo de arquivo não for suportado.
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")

        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            return self.load_pdf(file_path)
        elif suffix in [".txt", ".log"]:
            return self.load_text(file_path)
        elif suffix in [".md", ".markdown"]:
            return self.load_markdown(file_path)
        else:
            raise ValueError(
                f"Tipo de arquivo não suportado: {suffix}. "
                f"Suportados: .pdf, .txt, .log, .md, .markdown"
            )

    def load_text_content(
        self,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Processa texto direto (sem arquivo).

        Args:
            content: Conteúdo textual.
            metadata: Metadados opcionais.

        Returns:
            Lista de documentos processados.
        """
        try:
            logger.info(
                "Processando conteúdo textual",
                extra={"content_length": len(content)},
            )

            # Split em chunks
            chunks = self.text_splitter.split_text(content)

            # Formata documentos
            base_metadata = metadata or {}
            processed = []
            for i, chunk in enumerate(chunks):
                processed.append(
                    {
                        "content": chunk,
                        "metadata": {
                            **base_metadata,
                            "chunk_index": i,
                            "source": "direct_input",
                        },
                    }
                )

            logger.info(
                f"Conteúdo processado com sucesso",
                extra={"num_chunks": len(processed)},
            )

            return processed

        except Exception as e:
            logger.error(
                f"Erro ao processar conteúdo: {str(e)}",
                extra={"error": str(e)},
            )
            raise

