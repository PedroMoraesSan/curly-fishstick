"""Construção do grafo LangGraph para orquestração do workflow."""
from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.nodes import agent_node, rag_node, tool_node, response_node
import logging

logger = logging.getLogger(__name__)


def create_agent_graph():
    """
    Cria e compila o grafo do agente com workflow:
    
    1. agent_node: Decide o que fazer
    2. Condicional: Precisa RAG?
       - Sim → rag_node
       - Não → pula
    3. Condicional: Precisa Tools?
       - Sim → tool_node
       - Não → pula
    4. response_node: Gera resposta final
    5. END
    
    Returns:
        Grafo compilado pronto para execução
    """
    
    # Cria o grafo
    workflow = StateGraph(AgentState)
    
    # Adiciona nós
    workflow.add_node("agent", agent_node)
    workflow.add_node("rag", rag_node)
    workflow.add_node("tools", tool_node)
    workflow.add_node("response", response_node)
    
    # Define o ponto de entrada
    workflow.set_entry_point("agent")
    
    # Adiciona edges
    # Após agent, vai para response (simplificado por enquanto)
    workflow.add_edge("agent", "response")
    
    # Após response, termina
    workflow.add_edge("response", END)
    
    # Compila o grafo
    graph = workflow.compile()
    
    logger.info("Grafo LangGraph criado e compilado com sucesso")
    
    return graph


def should_use_rag(state: AgentState) -> str:
    """
    Decide se deve usar RAG baseado no estado.
    
    Returns:
        "rag" ou "skip_rag"
    """
    if state.get("needs_rag", False):
        logger.info("→ Usando RAG")
        return "rag"
    else:
        logger.info("→ Pulando RAG")
        return "skip_rag"


def should_use_tools(state: AgentState) -> str:
    """
    Decide se deve usar Tools baseado no estado.
    
    Returns:
        "tools" ou "skip_tools"
    """
    if state.get("needs_tools", False) and state.get("tools_to_use"):
        logger.info("→ Usando Tools")
        return "tools"
    else:
        logger.info("→ Pulando Tools")
        return "skip_tools"
