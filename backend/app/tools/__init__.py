"""Sistema modular de ferramentas para o agente."""
from typing import Dict, List, Callable, Any, Optional
from abc import ABC, abstractmethod


class BaseTool(ABC):
    """Classe base para todas as ferramentas."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    def run(self, **kwargs) -> Any:
        """Executa a ferramenta."""
        pass
    
    def get_tool_definition(self) -> Dict[str, Any]:
        """Retorna a definição da ferramenta para o LLM."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.get_parameters()
        }
    
    @abstractmethod
    def get_parameters(self) -> Dict[str, Any]:
        """Retorna o schema dos parâmetros."""
        pass


# Registro automático de tools
_registered_tools: Dict[str, BaseTool] = {}


def register_tool(tool: BaseTool):
    """Registra uma ferramenta no sistema."""
    _registered_tools[tool.name] = tool


def get_tool(name: str) -> Optional[BaseTool]:
    """Obtém uma ferramenta pelo nome."""
    return _registered_tools.get(name)


def get_all_tools() -> Dict[str, BaseTool]:
    """Retorna todas as ferramentas registradas."""
    return _registered_tools.copy()


def get_tools_info() -> List[Dict[str, Any]]:
    """Retorna informações de todas as ferramentas."""
    return [tool.get_tool_definition() for tool in _registered_tools.values()]
