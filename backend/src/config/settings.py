"""
Configurações centralizadas do sistema usando Pydantic Settings.
"""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações da aplicação carregadas de variáveis de ambiente."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # =============================================================================
    # API Keys (obrigatórias)
    # =============================================================================
    groq_api_key: str = Field(..., description="Groq API key para LLM")
    cohere_api_key: str = Field(..., description="Cohere API key para embeddings")

    # =============================================================================
    # Application Settings
    # =============================================================================
    environment: str = Field(default="development", description="Ambiente de execução")
    log_level: str = Field(default="INFO", description="Nível de log")
    api_host: str = Field(default="0.0.0.0", description="Host da API")
    api_port: int = Field(default=8000, description="Porta da API")

    # =============================================================================
    # LLM Configuration (Groq)
    # =============================================================================
    model_name: str = Field(
        default="llama-3.3-70b-versatile",
        description="Nome do modelo Groq",
    )
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Temperatura do LLM")
    max_tokens: int = Field(default=2048, gt=0, description="Máximo de tokens na resposta")

    # =============================================================================
    # RAG Configuration
    # =============================================================================
    cohere_embedding_model: str = Field(
        default="embed-multilingual-v3.0",
        description="Modelo de embedding Cohere",
    )
    chroma_persist_dir: str = Field(
        default="./data/vectorstore",
        description="Diretório de persistência ChromaDB",
    )
    chroma_collection_name: str = Field(
        default="documents",
        description="Nome da coleção ChromaDB",
    )
    chunk_size: int = Field(default=1000, gt=0, description="Tamanho dos chunks de texto")
    chunk_overlap: int = Field(default=200, ge=0, description="Sobreposição entre chunks")
    rag_top_k: int = Field(default=4, gt=0, description="Número de documentos a recuperar")

    # =============================================================================
    # Tools Configuration
    # =============================================================================
    web_search_max_results: int = Field(
        default=3,
        gt=0,
        description="Número máximo de resultados de busca web",
    )
    sqlite_db_path: str = Field(
        default="./data/database.db",
        description="Caminho do banco SQLite",
    )

    # =============================================================================
    # MCP Configuration
    # =============================================================================
    mcp_timeout: int = Field(default=30, gt=0, description="Timeout para chamadas MCP")
    mcp_retry_attempts: int = Field(default=3, gt=0, description="Tentativas de retry MCP")

    # =============================================================================
    # API Configuration
    # =============================================================================
    cors_origins: str = Field(
        default='["http://localhost:3000", "http://localhost:8080"]',
        description="Origens permitidas para CORS",
    )
    cors_allow_credentials: bool = Field(
        default=True,
        description="Permitir credenciais CORS",
    )
    cors_allow_methods: str = Field(
        default='["*"]',
        description="Métodos permitidos CORS",
    )
    cors_allow_headers: str = Field(
        default='["*"]',
        description="Headers permitidos CORS",
    )
    session_timeout: int = Field(
        default=3600,
        gt=0,
        description="Timeout de sessão em segundos",
    )

    # =============================================================================
    # Validators
    # =============================================================================
    @field_validator("groq_api_key", "cohere_api_key")
    @classmethod
    def validate_api_keys(cls, v: str, info: Any) -> str:
        """Valida que as API keys não estão vazias."""
        if not v or v == f"your_{info.field_name}_here":
            raise ValueError(
                f"{info.field_name} não configurada. "
                f"Configure a variável de ambiente {info.field_name.upper()}."
            )
        return v

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Valida o nível de log."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(f"log_level deve ser um de: {', '.join(valid_levels)}")
        return v_upper

    @field_validator("cors_origins", "cors_allow_methods", "cors_allow_headers")
    @classmethod
    def parse_json_field(cls, v: str) -> list[str]:
        """Parse campos JSON."""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                raise ValueError(f"Formato JSON inválido: {v}")
        return v

    # =============================================================================
    # Properties
    # =============================================================================
    @property
    def is_development(self) -> bool:
        """Verifica se está em ambiente de desenvolvimento."""
        return self.environment.lower() == "development"

    @property
    def is_production(self) -> bool:
        """Verifica se está em ambiente de produção."""
        return self.environment.lower() == "production"

    @property
    def chroma_persist_path(self) -> Path:
        """Retorna o Path do diretório de persistência do ChromaDB."""
        return Path(self.chroma_persist_dir)

    @property
    def sqlite_db_path_absolute(self) -> Path:
        """Retorna o Path absoluto do banco SQLite."""
        return Path(self.sqlite_db_path).resolve()

    def ensure_directories(self) -> None:
        """Garante que os diretórios necessários existem."""
        self.chroma_persist_path.mkdir(parents=True, exist_ok=True)
        self.sqlite_db_path_absolute.parent.mkdir(parents=True, exist_ok=True)
        Path("./data/documents").mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """
    Retorna uma instância singleton das configurações.
    
    O decorator @lru_cache garante que apenas uma instância é criada.
    """
    settings = Settings()
    settings.ensure_directories()
    return settings

