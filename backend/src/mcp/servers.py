"""
Configuração de servidores MCP.
"""

from typing import Any

from src.utils.logger import get_logger

logger = get_logger(__name__)


def get_mcp_servers() -> list[dict[str, Any]]:
    """
    Retorna configurações dos servidores MCP disponíveis.

    Returns:
        Lista de configurações de servidores.
    """
    servers = [
        {
            "name": "filesystem",
            "description": "Acesso read-only a arquivos locais",
            "type": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", "./data/documents"],
            "enabled": True,
        },
        {
            "name": "sqlite",
            "description": "Consultas read-only a banco SQLite",
            "type": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-sqlite", "./data/database.db"],
            "enabled": True,
        },
        {
            "name": "http",
            "description": "Chamadas HTTP genéricas",
            "type": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-http"],
            "enabled": False,  # Desabilitado por padrão
        },
    ]

    logger.debug(f"Configurados {len(servers)} servidores MCP")
    return servers


def get_enabled_servers() -> list[dict[str, Any]]:
    """
    Retorna apenas servidores habilitados.

    Returns:
        Lista de servidores habilitados.
    """
    all_servers = get_mcp_servers()
    enabled = [s for s in all_servers if s.get("enabled", False)]

    logger.info(f"{len(enabled)} servidores MCP habilitados")
    return enabled


def get_server_config(name: str) -> dict[str, Any] | None:
    """
    Obtém configuração de um servidor específico.

    Args:
        name: Nome do servidor.

    Returns:
        Configuração do servidor ou None se não encontrado.
    """
    servers = get_mcp_servers()
    for server in servers:
        if server["name"] == name:
            return server
    return None

