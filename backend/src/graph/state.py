"""
Definição do estado do grafo LangGraph.
"""

from typing import Any, TypedDict

from langchain_core.messages import BaseMessage


class GraphState(TypedDict):
    """
    Estado do grafo LangGraph.

    Attributes:
        messages: Lista de mensagens da conversa.
        context: Contexto recuperado do RAG.
        tool_calls: Lista de chamadas de ferramentas realizadas.
        mcp_data: Dados retornados de servidores MCP.
        next_step: Próximo passo do fluxo (usado para roteamento).
        session_id: ID único da sessão.
        metadata: Metadados adicionais da execução.
        user_message: Mensagem original do usuário (para referência).
        final_response: Resposta final gerada.
    """

    messages: list[BaseMessage]
    context: str
    tool_calls: list[dict[str, Any]]
    mcp_data: dict[str, Any]
    next_step: str
    session_id: str
    metadata: dict[str, Any]
    user_message: str
    final_response: str

