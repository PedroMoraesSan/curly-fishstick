# 🏗️ Arquitetura do Sistema - LangGraph Chatbot

## Visão Geral da Arquitetura

O LangGraph Chatbot é composto por três camadas principais:

```
┌──────────────────────────────────────────────────────────────────┐
│                         Frontend Layer                           │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  HTML5 + CSS3 + Vanilla JavaScript                         │ │
│  │  - Interface de Terminal Retrô                             │ │
│  │  - Comunicação via REST API                                │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP REST API
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│                        Backend Layer (FastAPI)                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  API Routes (/api/chat, /api/tools, /api/rag)             │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              │                                   │
│                              ▼                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  LangGraph Agent Workflow                                  │ │
│  │  ┌──────────┐  ┌─────────┐  ┌─────────┐  ┌────────────┐ │ │
│  │  │  Agent   │→ │   RAG   │→ │  Tools  │→ │  Response  │ │ │
│  │  │   Node   │  │   Node  │  │   Node  │  │    Node    │ │ │
│  │  └──────────┘  └─────────┘  └─────────┘  └────────────┘ │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Groq API   │     │  ChromaDB    │     │    Tools     │
│  (Llama 3)   │     │  Vectorstore │     │  Calculator  │
│              │     │              │     │  Web Search  │
└──────────────┘     └──────────────┘     │  DateTime    │
                                           └──────────────┘
```

---

## Componentes Detalhados

### 1. Frontend Layer

#### Estrutura
```
frontend/
├── index.html        # Interface principal
├── css/
│   └── style.css     # Estilos cyberpunk
└── js/
    └── app.js        # Lógica de comunicação
```

#### Responsabilidades
- Renderizar interface de chat estilo terminal
- Enviar mensagens para API via fetch
- Receber e exibir respostas do bot
- Exibir métricas (tools usadas, docs consultados)
- Manter estado da sessão localmente

#### Fluxo de Dados (Frontend)
```javascript
Usuário digita mensagem
    ↓
app.js: sendMessage()
    ↓
POST /api/chat com { message, session_id, use_rag, use_tools }
    ↓
Recebe ChatResponse { response, tools_used, rag_docs_count }
    ↓
addMessage() - Exibe no chat
    ↓
updateStatus() - Atualiza métricas
```

---

### 2. Backend Layer - API Routes

#### Arquivo: `app/routers/chat.py`

**Principais Endpoints:**

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/api/chat` | POST | Processa mensagens do usuário |
| `/api/tools` | GET | Lista ferramentas disponíveis |
| `/api/rag/ingest` | POST | Adiciona documentos ao RAG |
| `/api/rag/stats` | GET | Estatísticas do vectorstore |
| `/api/health` | GET | Health check |

#### Fluxo: POST /api/chat
```
1. Recebe ChatRequest
2. Cria AgentState inicial
   {
     "messages": [HumanMessage],
     "needs_rag": bool,
     "needs_tools": bool,
     ...
   }
3. Invoca LangGraph Agent
4. Processa resultado
5. Retorna ChatResponse
```

---

### 3. LangGraph Agent Workflow

#### Grafo de Execução
```
ENTRY POINT
    ↓
┌──────────────┐
│ Agent Node   │  ← Decisão inteligente
│              │  • Analisa mensagem
└──────────────┘  • Decide: RAG? Tools?
    │
    ├─→ needs_rag = true? → RAG Node
    │                         ↓
    │                    Busca docs relevantes
    │                         ↓
    └─────────────────────────┴─→ Tools? → Tools Node
                                       ↓       • Executa calculadora
                                       │       • Busca web
                                       │       • Data/hora
                                       │         ↓
                                       └─────────┴──→ Response Node
                                                          ↓
                                                   Gera resposta final
                                                       (com contexto RAG
                                                        + resultados Tools)
                                                          ↓
                                                         END
```

#### Nodes Detalhados

**Agent Node** (`app/agents/nodes.py`)
```python
def agent_node(state: AgentState):
    # 1. Obtém última mensagem
    # 2. Constrói prompt de sistema
    # 3. Chama LLM (Groq)
    # 4. Parse resposta JSON
    # 5. Atualiza estado:
    #    - needs_rag
    #    - needs_tools
    #    - tools_to_use
    #    - context
```

**RAG Node**
```python
def rag_node(state: AgentState):
    # 1. Obtém query
    # 2. Gera embedding
    # 3. Busca no ChromaDB
    # 4. Retorna documentos relevantes
    # 5. Atualiza retrieved_docs
```

**Tool Node**
```python
def tool_node(state: AgentState):
    # 1. Obtém lista de tools
    # 2. Para cada tool:
    #    - Carrega tool
    #    - Extrai parâmetros
    #    - Executa
    # 3. Coleta resultados
    # 4. Atualiza tool_results
```

**Response Node**
```python
def response_node(state: AgentState):
    # 1. Constrói contexto final
    #    - retrieved_docs
    #    - tool_results
    # 2. Prompt para LLM
    # 3. Gera resposta
    # 4. Adiciona ao histórico
    # 5. Retorna resposta final
```

---

### 4. RAG System (Retrieval Augmented Generation)

#### Componentes

**EmbeddingModel** (`app/rag/embeddings.py`)
- Modelo: `sentence-transformers/all-MiniLM-L6-v2`
- Gera vetores de 384 dimensões
- Usado para query e documentos

**VectorStore** (`app/rag/vectorstore.py`)
- Backend: ChromaDB (persistente)
- Similaridade: Coseno
- Operações: add_documents, similarity_search

**DocumentRetriever** (`app/rag/retriever.py`)
- Coordena embedding + busca
- Retorna top-k documentos

#### Fluxo RAG Completo
```
Documento Texto
    ↓
EmbeddingModel.embed_documents()
    ↓
[0.12, -0.45, ..., 0.89]  (vetor 384D)
    ↓
VectorStore.add_documents()
    ↓
ChromaDB Storage (persistente)
```

```
Query Usuário
    ↓
EmbeddingModel.embed_query()
    ↓
[0.15, -0.43, ..., 0.91]
    ↓
VectorStore.similarity_search()
    ↓
Documents similares (top-3)
    ↓
Enriquecimento da resposta
```

---

### 5. Tools System

#### Sistema Modular

**BaseTool** (classe abstrata)
```python
class BaseTool(ABC):
    def __init__(name, description)
    def run(**kwargs) -> Any  # Abstrata
    def get_parameters() -> Dict  # Abstrata
    def get_tool_definition() -> Dict
```

**Registro Automático**
```python
_registered_tools: Dict[str, BaseTool] = {}

def register_tool(tool: BaseTool):
    _registered_tools[tool.name] = tool
```

**Tools Disponíveis**

1. **CalculatorTool**
   - Expressões matemáticas
   - Funções: sqrt, abs, round
   - Constantes: pi, e

2. **WebSearchTool**
   - Busca na web (mockada)
   - Integração futura: DuckDuckGo API

3. **DateTimeTool**
   - Data/hora atual
   - Formatos: ISO, human, timestamp

#### Exemplo de Tool Personalizada
```python
from app.tools import BaseTool, register_tool

class MinhaTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="minha_tool",
            description="Descrição da tool"
        )
    
    def run(self, **kwargs):
        # Lógica aqui
        return resultado
    
    def get_parameters(self):
        return {
            "type": "object",
            "properties": {...}
        }

# Registra automaticamente
_minha_tool = MinhaTool()
register_tool(_minha_tool)
```

---

### 6. Agent State

#### Definição (`app/agents/state.py`)
```python
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    context: str
    retrieved_docs: List[Dict[str, Any]]
    tool_results: List[Dict[str, Any]]
    needs_rag: bool
    needs_tools: bool
    tools_to_use: List[str]
    session_id: str
```

#### Evolução do Estado
```
Initial State:
{
    messages: [HumanMessage("Olá")]
    needs_rag: False
    needs_tools: False
    tools_to_use: []
    ...
}

After Agent Node:
{
    messages: [HumanMessage("Olá")]
    needs_rag: False
    needs_tools: True  ← Atualizado
    tools_to_use: ["datetime"]  ← Atualizado
    ...
}

After Tools Node:
{
    ...
    tool_results: [{"tool": "datetime", "result": {...}}]
    ...
}

After Response Node:
{
    ...
    messages: [HumanMessage("Olá"), AIMessage("Olá! São 14:30 UTC")]
    ...
}
```

---

## Fluxo de Requisição Completo

### Exemplo: Usuário pergunta "Que horas são?"

```
1. Frontend (app.js)
   ┌─────────────────────────────────┐
   │ Usuário: "Que horas são?"       │
   │ Click: sendMessage()            │
   │ POST /api/chat                  │
   └─────────────────────────────────┘
           │
           ▼
2. Backend (chat.py)
   ┌─────────────────────────────────┐
   │ Recebe ChatRequest              │
   │ Cria AgentState                 │
   │ Invoca agent_graph              │
   └─────────────────────────────────┘
           │
           ▼
3. LangGraph Execution
   ┌─────────────────────────────────┐
   │ Agent Node                      │
   │ → LLM: "Preciso usar datetime?" │
   │ → Resposta: {"needs_tools":true}│
   │   tools_to_use: ["datetime"]    │
   └─────────────────────────────────┘
           │
           ▼
   ┌─────────────────────────────────┐
   │ Tool Node                       │
   │ → DateTimeTool.run()            │
   │ → Resultado: {...}              │
   └─────────────────────────────────┘
           │
           ▼
   ┌─────────────────────────────────┐
   │ Response Node                   │
   │ → Constrói contexto             │
   │ → LLM: "São 14:30 UTC"          │
   │ → Ret ADV                        │
   └─────────────────────────────────┘
           │
           ▼
4. Backend (chat.py)
   ┌─────────────────────────────────┐
   │ Processa resultado              │
   │ Cria ChatResponse               │
   │ {
   │   response: "São 14:30 UTC"
   │   tools_used: ["datetime"]
   │   ...
   │ }
   └─────────────────────────────────┘
           │
           ▼
5. Frontend (app.js)
   ┌─────────────────────────────────┐
   │ Recebe ChatResponse             │
   │ addMessage()                    │
   │ updateStatus()                  │
   │ Exibe: "São 14:30 UTC"          │
   └─────────────────────────────────┘
```

---

## Decisões de Arquitetura

### 1. Por que LangGraph?
- **Orquestração clara**: Workflow declarativo
- **Estado compartilhado**: TypedDict para type safety
- **Modularidade**: Nodes independentes
- **Debugging**: Logs por etapa
- **Extensibilidade**: Fácil adicionar novos nodes

### 2. Por que ChromaDB?
- **Simplicidade**: API simples
- **Persistência**: SQLite backend
- **Performance**: Busca rápida
- **Sem dependência**: Não precisa servidor

### 3. Por que Groq?
- **Rapidez**: LLM extremamente rápido
- **Gratuito**: Até 30 req/min
- **Modelos**: Llama 3, Mixtral
- **API simples**: Integração direta

### 4. Por que FastAPI?
- **Performance**: Async nativo
- **Documentação**: Auto-generated
- **Type safety**: Pydantic
- **Moderno**: Python 3.10+ features

---

## Padrões de Design Utilizados

### 1. Singleton Pattern
- `agent_graph`: Grafo única instância
- `vectorstore`: Conecta uma vez
- `embedding_model`: Carrega uma vez

### 2. Factory Pattern
- `register_tool()`: Registro automático
- `get_tool()`: Criação dinâmica

### 3. Strategy Pattern
- Tools: Toda tool implementa `run()`
- Permite trocar implementações

### 4. Template Method
- `BaseTool`: Define estrutura
- Subclasses implementam `run()`

---

## Pontos de Extensão

### Adicionar Novo Node
```python
# 1. Criar função node
def meu_node(state: AgentState) -> AgentState:
    # lógica
    return state

# 2. Adicionar ao grafo
workflow.add_node("meu_node", meu_node)

# 3. Adicionar edges
workflow.add_edge("agent", "meu_node")
```

### Adicionar Nova Tool
```python
class MinhaTool(BaseTool):
    def __init__(self):
        super().__init__(name="...", description="...")
    
    def run(self, **kwargs):
        return resultado

_minha_tool = MinhaTool()
register_tool(_minha_tool)
```

### Mudar Modelo LLM
```python
# config.py
model_name: str = "mixtral-8x7b-32768"  # Ao invés de llama3
```

### Personalizar Interface
- Editar `frontend/css/style.css`
- Modificar `frontend/index.html`
- Estender `frontend/js/app.js`

---

## Segurança

### Validações
- ✅ Pydantic schemas validam entrada
- ✅ Regex sanitiza expressões matemáticas
- ✅ Type hints em todo código

### Melhorias Sugeridas
- [ ] Rate limiting
- [ ] Autenticação
- [ ] HTTPS em produção
- [ ] Sanitização de outputs LLM
- [ ] Validação de inputs do usuário

---

## Performance

### Otimizações Atuais
- ✅ Embeddings em batch
- ✅ ChromaDB em memória
- ✅ Async FastAPI

### Otimizações Futuras
- [ ] Cache de embeddings
- [ ] Async tools
- [ ] Streaming de respostas
- [ ] Connection pooling
- [ ] CDN para frontend

---

## Monitoramento

### Logs
```
INFO - Agent decision: RAG=False, Tools=True
INFO - Tool executed: datetime
INFO - Response generated
```

### Métricas
- Tools usadas
- Docs RAG consultados
- Tempo de resposta

### Melhorias
- [ ] Prometheus metrics
- [ ] Structured logging
- [ ] Error tracking (Sentry)
- [ ] Dashboard de métricas

---

## Testes

### Estrutura Sugerida
```
tests/
├── test_agents/
│   ├── test_agent_node.py
│   ├── test_rag_node.py
│   └── test_tool_node.py
├── test_tools/
│   ├── test_calculator.py
│   └── test_datetime.py
└── test_api/
    └── test_chat.py
```

### Ferramentas
- `pytest` para testes unitários
- `httpx` para testes de API
- `mock` para mocks

---

**Esta arquitetura é escalável, modular e fácil de estender! 🚀**

