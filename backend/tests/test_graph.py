"""
Testes para LangGraph.
"""

import pytest

from src.graph.edges import route_after_classifier
from src.graph.state import GraphState
from src.graph.workflow import create_initial_state


def test_create_initial_state():
    """Testa criação de estado inicial."""
    state = create_initial_state(
        user_message="Olá",
        session_id="test-123",
    )

    assert state["user_message"] == "Olá"
    assert state["session_id"] == "test-123"
    assert state["messages"] == []
    assert state["context"] == ""
    assert state["tool_calls"] == []
    assert state["mcp_data"] == {}


def test_route_after_classifier_rag():
    """Testa roteamento para RAG."""
    state = GraphState(
        messages=[],
        context="",
        tool_calls=[],
        mcp_data={},
        next_step="rag",
        session_id="test",
        metadata={},
        user_message="test",
        final_response="",
    )

    route = route_after_classifier(state)
    assert route == "rag"


def test_route_after_classifier_tool():
    """Testa roteamento para tool."""
    state = GraphState(
        messages=[],
        context="",
        tool_calls=[],
        mcp_data={},
        next_step="tool",
        session_id="test",
        metadata={},
        user_message="test",
        final_response="",
    )

    route = route_after_classifier(state)
    assert route == "tool"


def test_route_after_classifier_invalid():
    """Testa roteamento com valor inválido."""
    state = GraphState(
        messages=[],
        context="",
        tool_calls=[],
        mcp_data={},
        next_step="invalid",
        session_id="test",
        metadata={},
        user_message="test",
        final_response="",
    )

    route = route_after_classifier(state)
    assert route == "direct"  # Fallback para direct

