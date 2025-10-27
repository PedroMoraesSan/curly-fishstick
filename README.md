# 🤖 LangGraph Chatbot - Documentação Completa

## 📋 Índice
- [Visão Geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Tecnologias](#tecnologias)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Como Rodar](#como-rodar)
- [Funcionalidades](#funcionalidades)
- [API Endpoints](#api-endpoints)
- [Fluxo de Dados](#fluxo-de-dados)

---

## 🎯 Visão Geral

O **LangGraph Chatbot** é uma aplicação de chatbot inteligente que combina **RAG (Retrieval Augmented Generation)**, **Ferramentas (Tools)** e **LangGraph** para criar um assistente virtual avançado. O projeto utiliza o modelo **Llama 3** através da API **Groq** para geração de texto.

### Características Principais
- ✅ Interface de terminal retrô com tema cyberpunk
- ✅ Sistema RAG com ChromaDB para busca em documentos
- ✅ Sistema modular de ferramentas (calculadora, busca web, data/hora)
- ✅ Orchestração com LangGraph para gerenciar fluxo de trabalho
- ✅ API RESTful com FastAPI
- ✅ Frontend JavaScript vanilla com interface moderna

---

## 🏗️ Arquitetura

### Backend (FastAPI)
```
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Application                     │
├─────────────────────────────────────────────────────────────┤
│  Router: /api/chat                                          │
│  │                                                           │
│  └─→ LangGraph Agent                                        │
│       │                                                     │
│       ├─→ Agent Node (Decisões)                            │
│       ├─→ RAG Node (Busca Documentos)                      │
│       ├─→ Tools Node (Execução Ferramentas)                │
│       └─→ Response Node (Resposta Final)                   │
└─────────────────────────────────────────────────────────────┘
```

### Componentes Principais

#### 1. **LangGraph Agent**
- **agent_node**: Analisa mensagens e decide ações (RAG, Tools, ou resposta direta)
- **rag_node**: Busca documentos relevantes no vectorstore
- **tool_node**: Executa ferramentas necessárias
- **response_node**: Gera resposta final combinando contextos

#### 2. **RAG System**
- **EmbeddingModel**: Gera embeddings usando SentenceTransformers
- **VectorStore**: Armazena e busca documentos usando ChromaDB
- **DocumentRetriever**: Coordena busca por similaridade

#### 3. **Tools System**
- Sistema modular com base em `BaseTool`
- Ferramentas disponíveis:
  - `calculator`: Cálculos matemáticos
  - `web_search`: Busca na web
  - `datetime`: Informações de data/hora

#### 4. **Frontend**
- Interface de terminal cyberpunk
- Comunicação via REST API
- Visualização de métricas (tools usadas, docs RAG)

---

## 🛠️ Tecnologias

### Backend
| Tecnologia | Versão | Uso |
|-----------|--------|-----|
| **Python** | 3.13 | Linguagem principal |
| **FastAPI** | 0.109.0 | Framework web |
| **LangGraph** | ≥0.2.0 | Orchestração de agentes |
| **LangChain** | ≥0.2.0 | Base para LLM |
| **LangChain-Groq** | 0.3.8 | Integração com Groq API |
| **ChromaDB** | ≥0.5.0 | Vectorstore |
| **Sentence-Transformers** | 2.3.1 | Embeddings |
| **Pydantic** | ≥2.7.4 | Validação de dados |

### Frontend
| Tecnologia | Uso |
|-----------|-----|
| **HTML5** | Estrutura |
| **CSS3** | Estilização (tema cyberpunk) |
| **JavaScript (Vanilla)** | Interatividade |

---

## 📁 Estrutura do Projeto

```
lang-graph/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # Aplicação FastAPI
│   │   ├── config.py               # Configurações
│   │   ├── agents/
│   │   │   ├── graph.py            # Construção do grafo LangGraph
│   │   │   ├── nodes.py            # Nós do workflow
│   │   │   └── state.py            # Estado do agente
│   │   ├── models/
│   │   │   └── schemas.py          # Modelos Pydantic
│   │   ├── rag/
│   │   │   ├── embeddings.py       # Modelo de embeddings
│   │   │   ├── vectorstore.py      # Gerenciamento do ChromaDB
│   │   │   └── retriever.py        # Busca de documentos
│   │   ├── routers/
│   │   │   └── chat.py             # Endpoints da API
│   │   └── tools/
│   │       ├── __init__.py         # Sistema de tools
│   │       ├── calculator.py       # Calculadora
│   │       ├── datetime_tool.py    # Data/hora
│   │       └── web_search.py       # Busca web
│   ├── data/
│   │   └── vectorstore/            # Dados persistentes do ChromaDB
│   ├── requirements.txt            # Dependências Python
│   └── venv/                       # Ambiente virtual
│
├── frontend/
│   ├── index.html                  # Interface principal
│   ├── css/
│   │   └── style.css               # Estilos
│   └── js/
│       └── app.js                  # Lógica frontend
│
└── README.md                       # Este arquivo
```

---

## ⚙️ Instalação

### Pré-requisitos
- Python 3.10+ instalado
- pip instalado
- Git (opcional)

### Passo 1: Clonar o Repositório
```bash
cd /Users/pauloismael/Documents/pedro/AI/lang-graph
```

### Passo 2: Criar Ambiente Virtual (Backend)
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

### Passo 3: Instalar Dependências
```bash
pip install -r requirements.txt
```

### Passo 4: Configurar Variáveis de Ambiente
```bash
cd ..
touch backend/.env
```

Edite o arquivo `.env` e adicione:
```env
GROQ_API_KEY=sua_chave_api_groq_aqui
ENVIRONMENT=development
LOG_LEVEL=INFO
```

**⚠️ IMPORTANTE**: 
- Você precisa obter uma API key do Groq em: https://console.groq.com/
- O modelo usado por padrão é `llama-3.3-70b-versatile` (mais recente e estável)

---

## 🚀 Como Rodar

### Backend (API)

1. **Ativar ambiente virtual**:
```bash
cd backend
source venv/bin/activate
```

2. **Iniciar o servidor**:
```bash
python -m app.main
```

Ou usando uvicorn diretamente:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

A API estará disponível em: `http://localhost:8000`

### Frontend

1. **Abrir o arquivo HTML**:
```bash
cd frontend
# Abrir index.html no navegador (Chrome recomendado)
```

Ou usar um servidor local simples:
```bash
# Python 3
python3 -m http.server 8080

# Node.js (http-server)
npx http-server -p 8080
```

Acesse: `http://localhost:8080`

### 📝 Documentação da API

Com o backend rodando, acesse:
- **Docs Interativos**: http://localhost:8000/docs
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## 🎨 Funcionalidades

### 1. Chat Inteligente
- Conversação contextual mantida por sessão
- Respostas geradas pelo modelo Llama 3 via Groq
- Decisão automática sobre uso de RAG e Tools

### 2. Sistema RAG
- Ingestão de documentos via API
- Busca por similaridade semântica
- Enriquecimento de respostas com contexto

**Como usar RAG:**
```python
# Adicionar documentos via API
POST http://localhost:8000/api/rag/ingest
{
  "documents": [
    {
      "content": "Seu texto aqui",
      "metadata": {"source": "documento1.txt"}
    }
  ]
}
```

### 3. Ferramentas Disponíveis

#### Calculadora
- Operações matemáticas básicas
- Funções (sqrt, abs, round)
- Constantes (pi, e)

#### Busca Web
- Busca de informações atualizadas
- Pesquisa em tempo real (mockado atualmente)

#### Data/Hora
- Informações de data e hora atual
- Formatos: ISO, human-readable, timestamp

### 4. Interface Visual
- Tema cyberpunk/retro
- Efeitos visuais (scanlines, glow)
- Animações suaves
- Indicadores de status em tempo real

---

## 🔌 API Endpoints

### Chat

#### `POST /api/chat`
Envia mensagem ao chatbot.

**Request:**
```json
{
  "message": "Olá, como você está?",
  "session_id": "opcional-uuid",
  "use_rag": true,
  "use_tools": true
}
```

**Response:**
```json
{
  "response": "Olá! Estou funcionando perfeitamente...",
  "session_id": "uuid-da-sessao",
  "tools_used": ["datetime"],
  "rag_docs_count": 2,
  "metadata": {
    "needs_rag": false,
    "needs_tools": true,
    "tools_to_use": ["datetime"]
  }
}
```

### Ferramentas

#### `GET /api/tools`
Lista todas as ferramentas disponíveis.

**Response:**
```json
[
  {
    "name": "calculator",
    "description": "Calcula expressões matemáticas",
    "parameters": {...}
  },
  ...
]
```

### RAG

#### `POST /api/rag/ingest`
Adiciona documentos ao vectorstore.

**Request:**
```json
{
  "documents": [
    {
      "content": "Conteúdo do documento...",
      "metadata": {"source": "fonte.pdf"}
    }
  ]
}
```

#### `GET /api/rag/stats`
Retorna estatísticas do vectorstore.

### Health Check

#### `GET /api/health`
Verifica status da API.

**Response:**
```json
{
  "status": "healthy",
  "service": "lang-graph-chatbot",
  "version": "1.0.0"
}
```

---

## 🔄 Fluxo de Dados

```
Usuário → Frontend → API → LangGraph Agent
                              │
                              ├─→ Agent Node (decisão)
                              │
                              ├─→ RAG Node (busca docs)
                              │   └─→ ChromaDB
                              │
                              ├─→ Tool Node (executa tools)
                              │   └─→ Calculator/WebSearch/Datetime
                              │
                              └─→ Response Node (gera resposta)
                                  └─→ Groq API (Llama 3)
                                      ↓
                              Resposta → Frontend → Usuário
```

### Exemplo de Fluxo Completo

1. **Usuário**: "Quanto é 15 * 25?"

2. **Agent Node**: Analisa e decide usar a calculadora

3. **Tool Node**: Executa `calculator.run("15 * 25")`
   - Resultado: `{"success": true, "result": 375}`

4. **Response Node**: Combina resultado e gera:
   - "O resultado de 15 * 25 é 375."

5. **Frontend**: Exibe resposta com indicador de tool usada

---

## 🔧 Configurações

### Arquivo `.env`
```env
# Groq API
GROQ_API_KEY=sua_chave_aqui

# Application
ENVIRONMENT=development  # development | production
LOG_LEVEL=INFO          # DEBUG | INFO | WARNING | ERROR

# RAG
VECTORSTORE_PATH=./data/vectorstore
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Model
MODEL_NAME=llama-3.3-70b-versatile  # Modelos disponíveis: llama-3.3-70b-versatile, llama-3.1-8b-instant, gemma2-9b-it
TEMPERATURE=0.7
MAX_TOKENS=2048
```

---

## 🐛 Troubleshooting

### Problema: "ModuleNotFoundError"
**Solução**: Certifique-se de que o ambiente virtual está ativo e todas as dependências estão instaladas.

### Problema: "GROQ_API_KEY not found"
**Solução**: Verifique se o arquivo `.env` existe e contém a chave correta.

### Problema: Frontend não conecta com API
**Solução**: Verifique se o backend está rodando na porta 8000 e se a URL no `app.js` está correta.

### Problema: ChromaDB errors
**Solução**: Delete a pasta `data/vectorstore/` e reinicie o servidor.

### Problema: "Model decommissioned" ou "model_no longer supported"
**Erro**: `The model 'llama3-70b-8192' has been decommissioned`
**Solução**: 
1. Atualize o arquivo `.env` com um modelo mais recente:
```env
MODEL_NAME=llama-3.3-70b-versatile
```
2. Modelos disponíveis atualizados: `llama-3.3-70b-versatile`, `llama-3.1-70b-versatile`, `llama-3.1-8b-instant`
3. Reinicie o servidor

---

## 📚 Próximos Passos

### Melhorias Sugeridas
- [ ] Implementar autenticação de usuários
- [ ] Adicionar mais ferramentas (email, calendário, etc.)
- [ ] Melhorar busca web com DuckDuckGo real
- [ ] Adicionar suporte para upload de PDFs
- [ ] Implementar streaming de respostas (SSE)
- [ ] Adicionar histórico de conversas persistente
- [ ] Implementar multi-user com isolamento de dados

### Extensões Possíveis
- Integração com Slack/Discord
- API para aplicativos móveis
- Dashboard administrativo
- Sistema de plugins para tools
- Suporte para múltiplos modelos LLM

---

## 📄 Licença

Este projeto é open source e está disponível para uso educacional e pessoal.

---

## 👥 Contribuindo

Contribuições são bem-vindas! Para contribuir:

1. Faça um fork do projeto
2. Crie uma branch para sua feature
3. Faça commit das mudanças
4. Envie um pull request

---

## 📞 Suporte

Para dúvidas ou problemas:
- Abra uma issue no GitHub
- Entre em contato com a equipe de desenvolvimento

---

**Desenvolvido com ❤️ usando LangGraph, Groq e FastAPI**

