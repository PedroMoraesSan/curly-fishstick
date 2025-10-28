"""
Nós do LangGraph.
"""

from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from src.graph.state import GraphState
from src.llm import (
    CLASSIFIER_PROMPT,
    DIRECT_RESPONSE_PROMPT,
    MCP_PROMPT,
    RAG_PROMPT,
    TOOL_PROMPT,
)
from src.llm.provider import get_llm
from src.rag.retriever import DocumentRetriever
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def input_classifier_node(state: GraphState) -> dict[str, Any]:
    """
    Classifica a intenção do usuário e decide o próximo passo.

    Args:
        state: Estado atual do grafo.

    Returns:
        Atualização do estado com next_step definido.
    """
    logger.info("Executando input_classifier_node")

    user_message = state["user_message"]

    try:
        # Gera prompt de classificação
        prompt = CLASSIFIER_PROMPT.format_messages(message=user_message)

        # Invoca LLM
        llm = get_llm()
        classification = await llm.ainvoke([{"role": msg.type, "content": msg.content} for msg in prompt])

        # Limpa e normaliza a resposta
        next_step = classification.strip().lower()

        # Validação
        valid_steps = ["rag", "tool", "mcp", "direct"]
        if next_step not in valid_steps:
            logger.warning(
                f"Classificação inválida: {next_step}, usando 'direct'",
                extra={"classification": next_step},
            )
            next_step = "direct"

        logger.info(
            "Classificação concluída",
            extra={"next_step": next_step},
        )

        return {
            "next_step": next_step,
            "metadata": {
                **state.get("metadata", {}),
                "classification": next_step,
            },
        }

    except Exception as e:
        logger.error(
            f"Erro no classifier node: {str(e)}",
            extra={"error": str(e)},
        )
        # Em caso de erro, vai direto para resposta
        return {
            "next_step": "direct",
            "metadata": {
                **state.get("metadata", {}),
                "classification_error": str(e),
            },
        }


async def rag_retriever_node(state: GraphState) -> dict[str, Any]:
    """
    Busca documentos relevantes no vector store.

    Args:
        state: Estado atual do grafo.

    Returns:
        Atualização do estado com contexto do RAG.
    """
    logger.info("Executando rag_retriever_node")

    user_message = state["user_message"]

    try:
        # Inicializa retriever
        retriever = DocumentRetriever()

        # Busca documentos
        documents = retriever.retrieve_and_rerank(
            query=user_message,
            top_k=8,  # Busca mais para re-ranking
            rerank_top_n=4,  # Mantém os 4 melhores
        )

        # Formata contexto
        context = retriever.format_documents_for_prompt(documents)

        logger.info(
            "RAG retrieval concluído",
            extra={"num_documents": len(documents)},
        )

        return {
            "context": context,
            "metadata": {
                **state.get("metadata", {}),
                "rag_docs_count": len(documents),
                "rag_executed": True,
            },
        }

    except Exception as e:
        logger.error(
            f"Erro no RAG node: {str(e)}",
            extra={"error": str(e)},
        )
        return {
            "context": "Erro ao recuperar documentos.",
            "metadata": {
                **state.get("metadata", {}),
                "rag_error": str(e),
            },
        }


async def tool_executor_node(state: GraphState) -> dict[str, Any]:
    """
    Executa ferramentas necessárias.

    Args:
        state: Estado atual do grafo.

    Returns:
        Atualização do estado com resultados das tools.
    """
    logger.info("Executando tool_executor_node")

    user_message = state["user_message"]

    try:
        # Import dinâmico para evitar circular dependency
        from src.tools import get_available_tools, select_and_execute_tool

        # Obtém ferramentas disponíveis
        tools = get_available_tools()

        # Seleciona e executa ferramenta
        tool_result = await select_and_execute_tool(user_message, tools)

        logger.info(
            "Tool execution concluída",
            extra={"tool_used": tool_result.get("tool_name")},
        )

        return {
            "tool_calls": [tool_result],
            "metadata": {
                **state.get("metadata", {}),
                "tools_used": [tool_result.get("tool_name")],
                "tool_executed": True,
            },
        }

    except Exception as e:
        logger.error(
            f"Erro no tool node: {str(e)}",
            extra={"error": str(e)},
        )
        return {
            "tool_calls": [
                {
                    "tool_name": "error",
                    "success": False,
                    "error": str(e),
                }
            ],
            "metadata": {
                **state.get("metadata", {}),
                "tool_error": str(e),
            },
        }


async def mcp_handler_node(state: GraphState) -> dict[str, Any]:
    """
    Interage com servidores MCP.

    Args:
        state: Estado atual do grafo.

    Returns:
        Atualização do estado com dados MCP.
    """
    logger.info("Executando mcp_handler_node")

    user_message = state["user_message"]

    try:
        # Import dinâmico para evitar circular dependency
        from src.mcp import get_mcp_client

        # Obtém cliente MCP
        client = get_mcp_client()

        # Lista recursos disponíveis
        resources = await client.list_resources()

        # Por enquanto, apenas retorna os recursos disponíveis
        # Em uma implementação completa, selecionaria e executaria recursos
        mcp_data = {
            "available_resources": resources,
            "message": "MCP resources available",
        }

        logger.info(
            "MCP handler concluído",
            extra={"num_resources": len(resources)},
        )

        return {
            "mcp_data": mcp_data,
            "metadata": {
                **state.get("metadata", {}),
                "mcp_executed": True,
            },
        }

    except Exception as e:
        logger.error(
            f"Erro no MCP node: {str(e)}",
            extra={"error": str(e)},
        )
        return {
            "mcp_data": {"error": str(e)},
            "metadata": {
                **state.get("metadata", {}),
                "mcp_error": str(e),
            },
        }


async def llm_responder_node(state: GraphState) -> dict[str, Any]:
    """
    Gera resposta usando o LLM baseado no contexto acumulado.

    Args:
        state: Estado atual do grafo.

    Returns:
        Atualização do estado com resposta final.
    """
    logger.info("Executando llm_responder_node")

    user_message = state["user_message"]
    next_step = state.get("next_step", "direct")
    context = state.get("context", "")
    tool_calls = state.get("tool_calls", [])
    mcp_data = state.get("mcp_data", {})

    try:
        llm = get_llm()

        # Seleciona prompt baseado no tipo de resposta
        if next_step == "rag" and context:
            prompt = RAG_PROMPT.format_messages(
                context=context,
                message=user_message,
            )

        elif next_step == "tool" and tool_calls:
            # Formata resultado das tools
            tool_result = tool_calls[0] if tool_calls else {}
            result_str = str(tool_result.get("result", "Nenhum resultado"))

            from src.tools import get_available_tools

            tools = get_available_tools()
            tools_desc = "\n".join([f"- {t['name']}: {t['description']}" for t in tools])

            prompt = TOOL_PROMPT.format_messages(
                available_tools=tools_desc,
                tool_result=result_str,
                message=user_message,
            )

        elif next_step == "mcp" and mcp_data:
            prompt = MCP_PROMPT.format_messages(
                mcp_data=str(mcp_data),
                message=user_message,
            )

        else:
            # Resposta direta
            prompt = DIRECT_RESPONSE_PROMPT.format_messages(message=user_message)

        # Invoca LLM
        response = await llm.ainvoke([{"role": msg.type, "content": msg.content} for msg in prompt])

        logger.info("Resposta gerada com sucesso")

        return {
            "final_response": response,
            "metadata": {
                **state.get("metadata", {}),
                "response_generated": True,
            },
        }

    except Exception as e:
        logger.error(
            f"Erro no LLM responder node: {str(e)}",
            extra={"error": str(e)},
        )
        return {
            "final_response": "Desculpe, ocorreu um erro ao gerar a resposta.",
            "metadata": {
                **state.get("metadata", {}),
                "llm_error": str(e),
            },
        }


async def output_formatter_node(state: GraphState) -> dict[str, Any]:
    """
    Formata a saída final.

    Args:
        state: Estado atual do grafo.

    Returns:
        Estado final formatado.
    """
    logger.info("Executando output_formatter_node")

    final_response = state.get("final_response", "Sem resposta disponível.")
    metadata = state.get("metadata", {})

    # Adiciona informações úteis ao metadata
    metadata["workflow_completed"] = True

    logger.info("Output formatado com sucesso")

    return {
        "final_response": final_response,
        "metadata": metadata,
    }

