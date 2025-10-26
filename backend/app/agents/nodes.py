"""Nós do workflow LangGraph."""
from typing import Dict, Any, Optional
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_groq import ChatGroq
from app.config import settings
from app.agents.state import AgentState
from app.tools import get_tool, get_all_tools
import logging
import json

logger = logging.getLogger(__name__)

# Inicializa LLM globalmente
llm = ChatGroq(
    groq_api_key=settings.groq_api_key,
    model_name=settings.model_name,
    temperature=settings.temperature,
    max_tokens=settings.max_tokens
)

# Componentes RAG serão inicializados sob demanda (lazy loading)
_embedding_model = None
_vectorstore = None
_retriever = None


def get_retriever():
    """Obtém ou cria o retriever (lazy loading)."""
    global _embedding_model, _vectorstore, _retriever
    
    if _retriever is None:
        logger.info("Inicializando componentes RAG...")
        from app.rag.embeddings import EmbeddingModel
        from app.rag.vectorstore import VectorStore
        from app.rag.retriever import DocumentRetriever
        
        _embedding_model = EmbeddingModel()
        _vectorstore = VectorStore(persist_directory=settings.vectorstore_path)
        _retriever = DocumentRetriever(_embedding_model, _vectorstore)
        logger.info("Componentes RAG inicializados")
    
    return _retriever


def agent_node(state: AgentState) -> AgentState:
    """
    Nó principal do agente - analisa a mensagem e decide próximas ações.
    
    Este é o cérebro do workflow. O agente:
    1. Analisa a mensagem do usuário
    2. Decide se precisa buscar no RAG
    3. Decide se precisa usar ferramentas
    4. Prepara o contexto para resposta
    """
    try:
        logger.info("=== AGENT NODE ===")
        
        # Última mensagem do usuário
        last_message = state["messages"][-1]
        
        # Constrói contexto do sistema
        system_prompt = """Você é um assistente inteligente e útil chamado Cursor Bot.

Você tem acesso a ferramentas e um sistema RAG (Retrieval Augmented Generation).

INSTRUÇÕES:
1. Analise a mensagem do usuário e determine:
   - Se precisa buscar informações no RAG (para perguntas sobre documentos conhecidos)
   - Se precisa usar ferramentas (calculadora, busca web, data/hora)
   - Se consegue responder diretamente

2. Responda APENAS com um JSON no formato:
{
    "needs_rag": true/false,
    "needs_tools": true/false,
    "tools_to_use": ["tool1", "tool2"],
    "reasoning": "breve explicação da decisão"
}

3. Ferramentas disponíveis:
- web_search: para buscar informações na web
- calculator: para cálculos matemáticos
- datetime: para informações de data/hora

IMPORTANTE: Responda SOMENTE com o JSON, sem texto adicional."""
        
        # Chama o LLM para decisão
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=last_message.content)
        ]
        
        response = llm.invoke(messages)
        
        # Parse da resposta (deve ser JSON)
        try:
            decision = json.loads(response.content)
            
            # Atualiza estado com decisões
            state["needs_rag"] = decision.get("needs_rag", False)
            state["needs_tools"] = decision.get("needs_tools", False)
            state["tools_to_use"] = decision.get("tools_to_use", [])
            state["context"] = decision.get("reasoning", "")
            
            logger.info(f"Decisão do agente: RAG={state['needs_rag']}, Tools={state['needs_tools']}")
            
        except json.JSONDecodeError:
            logger.error("Erro ao parsear resposta do agente")
            # Fallback: assume que não precisa de nada
            state["needs_rag"] = False
            state["needs_tools"] = False
            state["tools_to_use"] = []
        
        return state
        
    except Exception as e:
        logger.error(f"Erro no agent_node: {e}")
        return state


def rag_node(state: AgentState) -> AgentState:
    """
    Nó de RAG - busca documentos relevantes no vectorstore.
    """
    try:
        logger.info("=== RAG NODE ===")
        
        # Última mensagem do usuário
        last_message = state["messages"][-1]
        
        # Busca documentos relevantes
        retriever = get_retriever()
        docs = retriever.retrieve(last_message.content, top_k=3)
        
        # Atualiza estado
        state["retrieved_docs"] = docs
        
        logger.info(f"Documentos recuperados: {len(docs)}")
        
        return state
        
    except Exception as e:
        logger.error(f"Erro no rag_node: {e}")
        return state


def tool_node(state: AgentState) -> AgentState:
    """
    Nó de ferramentas - executa as ferramentas selecionadas.
    """
    try:
        logger.info("=== TOOL NODE ===")
        
        tools_to_use = state["tools_to_use"]
        results = []
        
        # Última mensagem do usuário
        last_message = state["messages"][-1]
        
        for tool_name in tools_to_use:
            tool = get_tool(tool_name)
            
            if tool:
                logger.info(f"Executando ferramenta: {tool_name}")
                
                # Aqui você pode chamar o LLM para extrair parâmetros
                # Por simplicidade, vamos passar a mensagem completa
                try:
                    result = tool.run(expression=last_message.content)
                    results.append({
                        "tool": tool_name,
                        "result": result
                    })
                except TypeError:
                    # Tenta com outros parâmetros
                    try:
                        result = tool.run(query=last_message.content)
                        results.append({
                            "tool": tool_name,
                            "result": result
                        })
                    except TypeError:
                        result = tool.run()
                        results.append({
                            "tool": tool_name,
                            "result": result
                        })
        
        state["tool_results"] = results
        logger.info(f"Ferramentas executadas: {len(results)}")
        
        return state
        
    except Exception as e:
        logger.error(f"Erro no tool_node: {e}")
        return state


def response_node(state: AgentState) -> AgentState:
    """
    Nó de resposta final - gera a resposta completa com contexto RAG + Tools.
    """
    try:
        logger.info("=== RESPONSE NODE ===")
        
        # Constrói prompt com contexto
        context_parts = []
        
        # Adiciona contexto RAG
        if state["retrieved_docs"]:
            context_parts.append("DOCUMENTOS RELEVANTES:")
            for doc in state["retrieved_docs"]:
                context_parts.append(f"- {doc['content'][:200]}...")
        
        # Adiciona resultados de ferramentas
        if state["tool_results"]:
            context_parts.append("RESULTADOS DE FERRAMENTAS:")
            for tool_result in state["tool_results"]:
                context_parts.append(f"{tool_result['tool']}: {tool_result['result']}")
        
        context = "\n".join(context_parts)
        
        # Prompt final
        system_prompt = f"""Você é um assistente inteligente e útil chamado Cursor Bot.

Use o contexto abaixo para responder ao usuário de forma clara e útil.

CONTEXTO:
{context}

IMPORTANTE: Se houver documentos relevantes ou resultados de ferramentas no contexto, use-os para enriquecer sua resposta."""
        
        # Última mensagem do usuário
        last_message = state["messages"][-1]
        
        messages = [
            SystemMessage(content=system_prompt),
            last_message
        ]
        
        # Gera resposta final
        response = llm.invoke(messages)
        
        # Adiciona resposta ao histórico
        state["messages"].append(AIMessage(content=response.content))
        
        logger.info("Resposta gerada com sucesso")
        
        return state
        
    except Exception as e:
        logger.error(f"Erro no response_node: {e}")
        return state
