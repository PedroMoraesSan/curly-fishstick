"""
Funções de roteamento (edges) do LangGraph.
"""

from typing import Literal

from src.graph.state import GraphState
from src.utils.logger import get_logger

logger = get_logger(__name__)


def route_after_classifier(
    state: GraphState,
) -> Literal["rag", "tool", "mcp", "direct"]:
    """
    Roteia após o classifier node baseado na intenção detectada.

    Args:
        state: Estado atual do grafo.

    Returns:
        Nome do próximo nó a executar.
    """
    next_step = state.get("next_step", "direct")

    logger.debug(
        "Roteamento após classifier",
        extra={"next_step": next_step},
    )

    # Validação
    valid_routes = ["rag", "tool", "mcp", "direct"]
    if next_step not in valid_routes:
        logger.warning(
            f"Next step inválido: {next_step}, usando 'direct'",
            extra={"next_step": next_step},
        )
        return "direct"

    return next_step  # type: ignore


def route_to_responder(state: GraphState) -> Literal["llm_responder"]:
    """
    Rota para o nó de resposta LLM após execução de RAG/Tool/MCP.

    Args:
        state: Estado atual do grafo.

    Returns:
        Nome do próximo nó (sempre llm_responder).
    """
    logger.debug("Roteando para LLM responder")
    return "llm_responder"


def route_to_output(state: GraphState) -> Literal["output_formatter"]:
    """
    Rota para o nó de formatação de saída.

    Args:
        state: Estado atual do grafo.

    Returns:
        Nome do próximo nó (sempre output_formatter).
    """
    logger.debug("Roteando para output formatter")
    return "output_formatter"


def should_continue(state: GraphState) -> Literal["continue", "end"]:
    """
    Decide se deve continuar o workflow ou finalizar.

    Args:
        state: Estado atual do grafo.

    Returns:
        "continue" para continuar ou "end" para finalizar.
    """
    metadata = state.get("metadata", {})

    # Verifica se já tem resposta final
    if state.get("final_response"):
        logger.debug("Workflow finalizado - resposta gerada")
        return "end"

    # Verifica se houve erro crítico
    if metadata.get("critical_error"):
        logger.debug("Workflow finalizado - erro crítico")
        return "end"

    # Continua o workflow
    logger.debug("Workflow continua")
    return "continue"

