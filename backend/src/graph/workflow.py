"""
Construção do grafo LangGraph completo.
"""

from langgraph.graph import END, StateGraph

from src.graph.edges import route_after_classifier, route_to_output, route_to_responder
from src.graph.nodes import (
    input_classifier_node,
    llm_responder_node,
    mcp_handler_node,
    output_formatter_node,
    rag_retriever_node,
    tool_executor_node,
)
from src.graph.state import GraphState
from src.utils.logger import get_logger

logger = get_logger(__name__)


def build_graph() -> StateGraph:
    """
    Constrói e retorna o grafo LangGraph completo.

    Returns:
        Grafo compilado pronto para execução.
    """
    logger.info("Construindo grafo LangGraph")

    # Inicializa o grafo
    workflow = StateGraph(GraphState)

    # =========================================================================
    # Adiciona os nós
    # =========================================================================
    workflow.add_node("classifier", input_classifier_node)
    workflow.add_node("rag", rag_retriever_node)
    workflow.add_node("tool", tool_executor_node)
    workflow.add_node("mcp", mcp_handler_node)
    workflow.add_node("direct", llm_responder_node)  # Resposta direta
    workflow.add_node("llm_responder", llm_responder_node)
    workflow.add_node("output_formatter", output_formatter_node)

    # =========================================================================
    # Define o entry point
    # =========================================================================
    workflow.set_entry_point("classifier")

    # =========================================================================
    # Adiciona edges condicionais após o classifier
    # =========================================================================
    workflow.add_conditional_edges(
        "classifier",
        route_after_classifier,
        {
            "rag": "rag",
            "tool": "tool",
            "mcp": "mcp",
            "direct": "direct",
        },
    )

    # =========================================================================
    # Edges dos nós de ação para LLM responder
    # =========================================================================
    # RAG -> LLM Responder
    workflow.add_edge("rag", "llm_responder")

    # Tool -> LLM Responder
    workflow.add_edge("tool", "llm_responder")

    # MCP -> LLM Responder
    workflow.add_edge("mcp", "llm_responder")

    # Direct já usa llm_responder_node, então vai direto para output
    workflow.add_edge("direct", "output_formatter")

    # =========================================================================
    # LLM Responder -> Output Formatter
    # =========================================================================
    workflow.add_edge("llm_responder", "output_formatter")

    # =========================================================================
    # Output Formatter -> END
    # =========================================================================
    workflow.add_edge("output_formatter", END)

    # =========================================================================
    # Compila o grafo
    # =========================================================================
    graph = workflow.compile()

    logger.info("Grafo LangGraph construído com sucesso")

    return graph


def create_initial_state(
    user_message: str,
    session_id: str,
    messages: list | None = None,
) -> GraphState:
    """
    Cria o estado inicial para o grafo.

    Args:
        user_message: Mensagem do usuário.
        session_id: ID da sessão.
        messages: Lista de mensagens anteriores (opcional).

    Returns:
        Estado inicial do grafo.
    """
    return GraphState(
        messages=messages or [],
        context="",
        tool_calls=[],
        mcp_data={},
        next_step="",
        session_id=session_id,
        metadata={},
        user_message=user_message,
        final_response="",
    )

