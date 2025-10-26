"""Configurações centralizadas da aplicação."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configurações da aplicação."""
    
    # Groq API
    groq_api_key: str
    
    # Application
    environment: str = "development"
    log_level: str = "INFO"
    
    # RAG
    vectorstore_path: str = "./data/vectorstore"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # Model
    model_name: str = "llama-3.3-70b-versatile"
    temperature: float = 0.7
    max_tokens: int = 2048
    
    # Paths
    base_dir: Path = Path(__file__).parent.parent.parent
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Instância global de configurações
settings = Settings()

# Criar diretórios necessários
os.makedirs(settings.vectorstore_path, exist_ok=True)
