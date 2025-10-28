# Dockerfile para LangGraph Backend

FROM python:3.11-slim

# Variáveis de ambiente
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    POETRY_VERSION=1.7.1 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=false

# Instala dependências do sistema
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Instala Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

# Adiciona Poetry ao PATH
ENV PATH="/root/.local/bin:$PATH"

# Define diretório de trabalho
WORKDIR /app

# Copia arquivos de configuração
COPY pyproject.toml ./

# Instala dependências (sem dev)
RUN poetry install --no-dev --no-root

# Copia código fonte
COPY src ./src
COPY data ./data

# Cria diretórios necessários
RUN mkdir -p data/documents data/vectorstore

# Expõe porta
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

# Comando de inicialização
CMD ["python", "src/main.py"]

