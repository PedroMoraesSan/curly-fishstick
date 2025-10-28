"""Sistema modular de ferramentas."""

from .base import BaseTool
from .calculator import CalculatorTool
from .database import DatabaseTool
from .web_search import WebSearchTool

# Registry de ferramentas disponíveis
_TOOLS_REGISTRY: dict[str, type[BaseTool]] = {
    "calculator": CalculatorTool,
    "web_search": WebSearchTool,
    "database": DatabaseTool,
}


def get_available_tools() -> list[dict[str, str]]:
    """
    Retorna lista de ferramentas disponíveis.

    Returns:
        Lista com informações das ferramentas.
    """
    tools = []
    for name, tool_class in _TOOLS_REGISTRY.items():
        tool = tool_class()
        tools.append(
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": str(tool.parameters_schema),
            }
        )
    return tools


def get_tool(name: str) -> BaseTool:
    """
    Obtém uma ferramenta pelo nome.

    Args:
        name: Nome da ferramenta.

    Returns:
        Instância da ferramenta.

    Raises:
        ValueError: Se a ferramenta não existir.
    """
    tool_class = _TOOLS_REGISTRY.get(name)
    if not tool_class:
        raise ValueError(f"Ferramenta '{name}' não encontrada")
    return tool_class()


async def select_and_execute_tool(
    user_message: str,
    available_tools: list[dict[str, str]],
) -> dict[str, any]:
    """
    Seleciona e executa a ferramenta apropriada.

    Args:
        user_message: Mensagem do usuário.
        available_tools: Ferramentas disponíveis.

    Returns:
        Resultado da execução.
    """
    # Lógica simples de seleção baseada em palavras-chave
    message_lower = user_message.lower()

    # Calculator
    if any(
        kw in message_lower
        for kw in ["calcular", "quanto é", "soma", "multiplicar", "+", "-", "*", "/"]
    ):
        tool = get_tool("calculator")
        result = await tool.arun(expression=user_message)
        return {
            "tool_name": "calculator",
            "success": result.get("success", False),
            "result": result,
        }

    # Web Search
    elif any(kw in message_lower for kw in ["buscar", "pesquisar", "procurar", "web"]):
        tool = get_tool("web_search")
        result = await tool.arun(query=user_message)
        return {
            "tool_name": "web_search",
            "success": result.get("success", False),
            "result": result,
        }

    # Database
    elif any(kw in message_lower for kw in ["banco", "database", "query", "sql"]):
        tool = get_tool("database")
        # Extrai query (simplificado)
        result = await tool.arun(query="SELECT 1")
        return {
            "tool_name": "database",
            "success": result.get("success", False),
            "result": result,
        }

    # Default: calculator para números
    else:
        tool = get_tool("calculator")
        result = await tool.arun(expression=user_message)
        return {
            "tool_name": "calculator",
            "success": result.get("success", False),
            "result": result,
        }


__all__ = [
    "BaseTool",
    "CalculatorTool",
    "WebSearchTool",
    "DatabaseTool",
    "get_available_tools",
    "get_tool",
    "select_and_execute_tool",
]

