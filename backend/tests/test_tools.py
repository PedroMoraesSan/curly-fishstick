"""
Testes para ferramentas.
"""

import pytest

from src.tools import get_available_tools, get_tool
from src.tools.calculator import CalculatorTool


def test_get_available_tools():
    """Testa listagem de ferramentas disponíveis."""
    tools = get_available_tools()

    assert len(tools) > 0
    assert all("name" in tool for tool in tools)
    assert all("description" in tool for tool in tools)

    tool_names = [tool["name"] for tool in tools]
    assert "calculator" in tool_names
    assert "web_search" in tool_names
    assert "database" in tool_names


def test_get_tool():
    """Testa obtenção de ferramenta específica."""
    tool = get_tool("calculator")

    assert isinstance(tool, CalculatorTool)
    assert tool.name == "calculator"


def test_get_tool_invalid():
    """Testa erro ao buscar ferramenta inválida."""
    with pytest.raises(ValueError, match="não encontrada"):
        get_tool("invalid_tool")


@pytest.mark.asyncio
async def test_calculator_tool_basic():
    """Testa calculadora básica."""
    calc = CalculatorTool()

    result = await calc.arun(expression="10 + 5")

    assert result["success"] is True
    assert result["result"] == 15


@pytest.mark.asyncio
async def test_calculator_tool_functions():
    """Testa calculadora com funções."""
    calc = CalculatorTool()

    # Teste sqrt
    result = await calc.arun(expression="sqrt(16)")
    assert result["success"] is True
    assert result["result"] == 4.0

    # Teste abs
    result = await calc.arun(expression="abs(-10)")
    assert result["success"] is True
    assert result["result"] == 10


def test_database_tool_validation():
    """Testa validação de queries SQL."""
    from src.tools.database import DatabaseInput

    # Query válida
    valid_input = DatabaseInput(query="SELECT * FROM users")
    assert valid_input.query.startswith("SELECT")

    # Query inválida
    with pytest.raises(ValueError):
        DatabaseInput(query="DROP TABLE users")

    with pytest.raises(ValueError):
        DatabaseInput(query="DELETE FROM users")

