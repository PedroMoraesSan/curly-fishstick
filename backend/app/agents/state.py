"""Definição do estado do agente LangGraph."""
from typing import TypedDict, List, Dict, Any, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """
    Estado do agente durante o processamento.
    
    Attributes:
        messages: Histórico de mensagens da conversa
        context: Contexto adicional para o agente
        retrieved_docs: Documentos recuperados do RAG
        tool_results: Resultados das ferramentas executadas
        needs_rag: Flag indicando se precisa buscar no RAG
        needs_tools: Flag indicando se precisa usar ferramentas
        tools_to_use: Lista de ferramentas a serem usadas
        session_id: ID da sessão de chat
    """
    # Histórico de mensagens - usa add_messages para merge automático
    messages: Annotated[List[BaseMessage], add_messages]
    
    # Contexto adicional
    context: str
    
    # RAG - documentos recuperados
    retrieved_docs: List[Dict[str, Any]]
    
    # Tool results
    tool_results: List[Dict[str, Any]]
    
    # Flags de decisão
    needs_rag: bool
    needs_tools: bool
    
    # Tools a serem usadas
    tools_to_use: List[str]
    
    # Session ID
    session_id: str
