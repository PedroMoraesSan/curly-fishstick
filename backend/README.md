# 🤖 LangGraph Chatbot Backend

Backend robusto e profissional para chatbot avançado utilizando **LangGraph**, **RAG**, **Tools** e **MCP**.

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Tecnologias](#tecnologias)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Como Executar](#como-executar)
- [API Endpoints](#api-endpoints)
- [Como Adicionar Componentes](#como-adicionar-componentes)
- [Testes](#testes)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Visão Geral

Este backend implementa um sistema de chatbot avançado com as seguintes características:

- **LangGraph**: Orquestração de fluxos conversacionais complexos
- **RAG (Retrieval-Augmented Generation)**: Busca em base de conhecimento
- **Tools**: Ferramentas executáveis (calculadora, busca web, banco de dados)
- **MCP (Model Context Protocol)**: Integração com serviços externos
- **Poetry**: Gerenciamento moderno de dependências
- **FastAPI**: API REST de alta performance
- **Scalar OpenAPI**: Documentação interativa e limpa

### Tecnologias Core

- **LLM**: Groq (modelos Llama configuráveis)
- **Embeddings**: Cohere `embed-multilingual-v3.0`
- **Vector Store**: ChromaDB (persistente e local)
- **Framework Web**: FastAPI + Uvicorn

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Application                     │
├─────────────────────────────────────────────────────────────┤
│  API Layer (routes.py)                                      │
│   │                                                          │
│   └─→ LangGraph Workflow                                    │
│        │                                                     │
│        ├─→ Input Classifier (classifica intenção)           │
│        │                                                     │
│        ├─→ RAG Node (busca documentos)                      │
│        │   └─→ ChromaDB + Cohere Embeddings                 │
│        │                                                     │
│        ├─→ Tool Node (executa ferramentas)                  │
│        │   ├─→ Calculator                                   │
│        │   ├─→ Web Search (DuckDuckGo)                      │
│        │   └─→ Database (SQLite)                            │
│        │                                                     │
│        ├─→ MCP Node (servidores externos)                   │
│        │   ├─→ Filesystem Server                            │
│        │   ├─→ SQLite Server                                │
│        │   └─→ HTTP Server                                  │
│        │                                                     │
│        ├─→ LLM Responder (gera resposta)                    │
│        │   └─→ Groq API                                     │
│        │                                                     │
│        └─→ Output Formatter (formata saída)                 │
└─────────────────────────────────────────────────────────────┘
```

### Fluxo de Execução

1. Usuário envia mensagem via `/api/chat`
2. **Classifier** analisa intenção (RAG/Tool/MCP/Direct)
3. Baseado na classificação:
   - **RAG**: Busca documentos relevantes no ChromaDB
   - **Tool**: Executa ferramenta apropriada
   - **MCP**: Consulta servidor MCP
   - **Direct**: Resposta direta do LLM
4. **LLM** gera resposta usando contexto coletado
5. **Formatter** formata resposta final
6. Retorna ao usuário com metadata

---

## 📁 Estrutura do Projeto

```
backend/
├── pyproject.toml              # Configuração Poetry
├── README.md                   # Este arquivo
├── .env.example                # Template de variáveis
├── .gitignore
│
├── src/
│   ├── __init__.py
│   ├── main.py                 # Entry point FastAPI
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py         # Pydantic Settings
│   │
│   ├── graph/                  # LangGraph
│   │   ├── __init__.py
│   │   ├── state.py            # Estado do grafo
│   │   ├── nodes.py            # Nós (classifier, rag, tool, etc)
│   │   ├── edges.py            # Roteamento condicional
│   │   └── workflow.py         # Construção do grafo
│   │
│   ├── rag/                    # Sistema RAG
│   │   ├── __init__.py
│   │   ├── embeddings.py       # Cohere embeddings
│   │   ├── vectorstore.py      # ChromaDB manager
│   │   ├── retriever.py        # Busca e re-ranking
│   │   └── document_loader.py  # Processamento de docs
│   │
│   ├── llm/                    # LLM Provider
│   │   ├── __init__.py
│   │   ├── provider.py         # Groq wrapper
│   │   └── prompts.py          # Templates de prompts
│   │
│   ├── tools/                  # Ferramentas
│   │   ├── __init__.py
│   │   ├── base.py             # Classe base
│   │   ├── calculator.py       # Calculadora
│   │   ├── web_search.py       # Busca web
│   │   └── database.py         # Consulta SQLite
│   │
│   ├── mcp/                    # Model Context Protocol
│   │   ├── __init__.py
│   │   ├── client.py           # Cliente MCP
│   │   ├── servers.py          # Configurações
│   │   └── handlers.py         # Handlers
│   │
│   ├── api/                    # FastAPI
│   │   ├── __init__.py
│   │   ├── routes.py           # Endpoints
│   │   ├── schemas.py          # Pydantic schemas
│   │   └── middleware.py       # CORS, logging, etc
│   │
│   └── utils/                  # Utilitários
│       ├── __init__.py
│       ├── logger.py           # Logging estruturado
│       └── helpers.py          # Funções auxiliares
│
├── tests/                      # Testes
│   ├── __init__.py
│   ├── conftest.py            # Fixtures pytest
│   ├── test_config.py
│   ├── test_rag.py
│   ├── test_tools.py
│   ├── test_graph.py
│   └── test_api.py
│
└── data/                       # Dados
    ├── documents/              # Documentos para RAG
    └── vectorstore/            # ChromaDB persistente
```

---

## ⚙️ Instalação

### Pré-requisitos

- Python 3.11+
- Poetry instalado
- API Keys:
  - [Groq API](https://console.groq.com/)
  - [Cohere API](https://dashboard.cohere.com/)

### Passo 1: Instalar Poetry (se necessário)

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### Passo 2: Instalar Dependências

```bash
cd backend
poetry install
```

Isso criará um ambiente virtual e instalará todas as dependências.

### Passo 3: Ativar Ambiente Virtual

```bash
poetry shell
```

---

## 🔧 Configuração

### 1. Criar arquivo `.env`

```bash
cp .env.example .env
```

### 2. Editar `.env` com suas credenciais

```env
# API Keys (OBRIGATÓRIO)
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx
COHERE_API_KEY=xxxxxxxxxxxxxxxxxxxxx

# Application
ENVIRONMENT=development
LOG_LEVEL=INFO

# LLM (Groq)
MODEL_NAME=llama-3.3-70b-versatile
TEMPERATURE=0.7
MAX_TOKENS=2048

# RAG
COHERE_EMBEDDING_MODEL=embed-multilingual-v3.0
CHROMA_PERSIST_DIR=./data/vectorstore
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
RAG_TOP_K=4

# Tools
WEB_SEARCH_MAX_RESULTS=3
SQLITE_DB_PATH=./data/database.db

# API
API_HOST=0.0.0.0
API_PORT=8000
```

### Modelos Groq Disponíveis

- `llama-3.3-70b-versatile` (recomendado)
- `llama-3.1-70b-versatile`
- `llama-3.1-8b-instant` (mais rápido)
- `mixtral-8x7b-32768`

---

## 🚀 Como Executar

### Método 1: Via Poetry

```bash
poetry run python src/main.py
```

### Método 2: Via Uvicorn

```bash
poetry run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Método 3: Dentro do Shell Poetry

```bash
poetry shell
python src/main.py
```

### Acessar Documentação

Com o servidor rodando:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/health

---

## 📡 API Endpoints

### Chat

#### `POST /api/chat`

Envia mensagem ao chatbot.

**Request:**

```json
{
  "message": "Quanto é 15 * 25?",
  "session_id": "opcional-uuid",
  "use_rag": true,
  "use_tools": true
}
```

**Response:**

```json
{
  "response": "O resultado de 15 * 25 é 375.",
  "session_id": "uuid-da-sessao",
  "metadata": {
    "classification": "tool",
    "tools_used": ["calculator"],
    "tool_executed": true
  }
}
```

### Documentos

#### `POST /api/documents/upload`

Upload de documento para RAG.

```json
{
  "content": "Conteúdo do documento...",
  "metadata": {
    "source": "documento.txt",
    "category": "tutorial"
  }
}
```

#### `GET /api/documents/stats`

Estatísticas do vector store.

### Ferramentas

#### `GET /api/tools`

Lista ferramentas disponíveis.

### Sistema

#### `GET /api/health`

Health check do serviço.

---

## 🔨 Como Adicionar Componentes

### Adicionar Nova Ferramenta

1. Crie arquivo em `src/tools/sua_tool.py`:

```python
from pydantic import BaseModel, Field
from src.tools.base import BaseTool

class SuaToolInput(BaseModel):
    param: str = Field(..., description="Descrição")

class SuaTool(BaseTool):
    @property
    def name(self) -> str:
        return "sua_tool"

    @property
    def description(self) -> str:
        return "Descrição da sua tool"

    @property
    def parameters_schema(self) -> type[BaseModel]:
        return SuaToolInput

    def _run(self, param: str) -> dict:
        # Implementação síncrona
        return {"success": True, "result": "..."}

    async def _arun(self, param: str) -> dict:
        # Implementação assíncrona
        return self._run(param)
```

2. Registre em `src/tools/__init__.py`:

```python
from .sua_tool import SuaTool

_TOOLS_REGISTRY["sua_tool"] = SuaTool
```

### Adicionar Novo Nó no LangGraph

1. Adicione função em `src/graph/nodes.py`:

```python
async def seu_node(state: GraphState) -> dict[str, Any]:
    # Implementação
    return {"metadata": {...}}
```

2. Registre em `src/graph/workflow.py`:

```python
workflow.add_node("seu_node", seu_node)
workflow.add_edge("anterior", "seu_node")
```

---

## 🧪 Testes

### Executar Todos os Testes

```bash
poetry run pytest
```

### Com Coverage

```bash
poetry run pytest --cov=src --cov-report=html
```

### Testes Específicos

```bash
poetry run pytest tests/test_tools.py
poetry run pytest tests/test_api.py -v
```

### Code Quality

```bash
# Formatação
poetry run black .

# Linting
poetry run ruff check .

# Type Checking
poetry run mypy src
```

---

## 🐛 Troubleshooting

### Erro: "GROQ_API_KEY not found"

**Solução**: Verifique se o arquivo `.env` existe e contém a chave correta.

```bash
cat .env | grep GROQ_API_KEY
```

### Erro: "ModuleNotFoundError"

**Solução**: Certifique-se de estar no ambiente Poetry:

```bash
poetry shell
poetry install
```

### ChromaDB Errors

**Solução**: Delete a pasta de persistência e reinicie:

```bash
rm -rf data/vectorstore
poetry run python src/main.py
```

### Porta já em uso

**Solução**: Mude a porta no `.env`:

```env
API_PORT=8001
```

### LLM Response Errors

**Solução**: Verifique se o modelo está disponível no Groq. Use um modelo mais recente:

```env
MODEL_NAME=llama-3.3-70b-versatile
```

---

## 📚 Comandos Úteis

```bash
# Instalar nova dependência
poetry add nome-do-pacote

# Instalar dependência de dev
poetry add --group dev nome-do-pacote

# Atualizar dependências
poetry update

# Ver dependências instaladas
poetry show

# Exportar requirements.txt
poetry export -f requirements.txt --output requirements.txt

# Limpar cache
poetry cache clear . --all
```

---

## 🔒 Segurança

- ✅ API keys nunca commitadas
- ✅ Validação de inputs com Pydantic
- ✅ Queries SQL read-only
- ✅ CORS configurável
- ✅ Rate limiting (TODO)
- ✅ Sanitização de dados

---

## 📈 Performance

- Caching de embeddings
- Lazy loading de componentes
- Connection pooling (SQLite)
- Retry com exponential backoff
- Logging estruturado

---

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/sua-feature`)
3. Commit suas mudanças (`git commit -m 'Adiciona feature X'`)
4. Push para a branch (`git push origin feature/sua-feature`)
5. Abra um Pull Request

---

## 📄 Licença

Este projeto é open source e está disponível para uso educacional e comercial.

---

**Desenvolvido com ❤️ usando LangGraph, Groq, Cohere e FastAPI**

