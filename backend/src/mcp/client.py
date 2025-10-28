"""
Cliente MCP (Model Context Protocol).
"""

import asyncio
from functools import lru_cache
from typing import Any

from src.config import get_settings
from src.mcp.servers import get_enabled_servers
from src.utils.logger import get_logger

logger = get_logger(__name__)


class MCPClient:
    """Cliente para interagir com servidores MCP."""

    def __init__(self, timeout: int | None = None, retry_attempts: int | None = None):
        """
        Inicializa o cliente MCP.

        Args:
            timeout: Timeout para operações em segundos.
            retry_attempts: Número de tentativas de retry.
        """
        settings = get_settings()

        self.timeout = timeout or settings.mcp_timeout
        self.retry_attempts = retry_attempts or settings.mcp_retry_attempts

        self._servers: dict[str, Any] = {}
        self._resources_cache: dict[str, list[dict[str, Any]]] = {}

        logger.info(
            "MCPClient inicializado",
            extra={
                "timeout": self.timeout,
                "retry_attempts": self.retry_attempts,
            },
        )

    async def connect_server(self, server_config: dict[str, Any]) -> bool:
        """
        Conecta a um servidor MCP.

        Args:
            server_config: Configuração do servidor.

        Returns:
            True se conectou com sucesso.
        """
        server_name = server_config["name"]

        try:
            logger.info(f"Conectando ao servidor MCP: {server_name}")

            # Implementação simplificada - em produção, usaria o SDK MCP real
            # Aqui apenas simula a conexão
            self._servers[server_name] = {
                "config": server_config,
                "connected": True,
                "resources": [],
            }

            logger.info(f"Conectado ao servidor MCP: {server_name}")
            return True

        except Exception as e:
            logger.error(
                f"Erro ao conectar ao servidor {server_name}: {str(e)}",
                extra={"error": str(e)},
            )
            return False

    async def disconnect_server(self, server_name: str) -> None:
        """
        Desconecta de um servidor MCP.

        Args:
            server_name: Nome do servidor.
        """
        if server_name in self._servers:
            logger.info(f"Desconectando do servidor: {server_name}")
            del self._servers[server_name]
            self._resources_cache.pop(server_name, None)

    async def connect_all_servers(self) -> None:
        """Conecta a todos os servidores habilitados."""
        enabled_servers = get_enabled_servers()

        logger.info(f"Conectando a {len(enabled_servers)} servidores MCP")

        tasks = [self.connect_server(server) for server in enabled_servers]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        successful = sum(1 for r in results if r is True)
        logger.info(f"Conectado a {successful}/{len(enabled_servers)} servidores")

    async def list_resources(self, server_name: str | None = None) -> list[dict[str, Any]]:
        """
        Lista recursos disponíveis.

        Args:
            server_name: Nome do servidor (None para todos).

        Returns:
            Lista de recursos.
        """
        try:
            if server_name:
                # Lista recursos de um servidor específico
                if server_name in self._resources_cache:
                    logger.debug(f"Recursos do cache para {server_name}")
                    return self._resources_cache[server_name]

                # Simula busca de recursos (em produção, chamaria o servidor real)
                resources = self._mock_list_resources(server_name)
                self._resources_cache[server_name] = resources
                return resources

            else:
                # Lista recursos de todos os servidores
                all_resources = []
                for srv_name in self._servers.keys():
                    resources = await self.list_resources(srv_name)
                    all_resources.extend(resources)
                return all_resources

        except Exception as e:
            logger.error(
                f"Erro ao listar recursos: {str(e)}",
                extra={"error": str(e)},
            )
            return []

    def _mock_list_resources(self, server_name: str) -> list[dict[str, Any]]:
        """
        Mock de listagem de recursos (substituir por implementação real).

        Args:
            server_name: Nome do servidor.

        Returns:
            Lista mock de recursos.
        """
        mock_resources = {
            "filesystem": [
                {
                    "name": "read_file",
                    "description": "Lê conteúdo de arquivo",
                    "parameters": {"path": "string"},
                },
                {
                    "name": "list_directory",
                    "description": "Lista arquivos em diretório",
                    "parameters": {"path": "string"},
                },
            ],
            "sqlite": [
                {
                    "name": "query",
                    "description": "Executa query SQL",
                    "parameters": {"sql": "string"},
                },
                {
                    "name": "list_tables",
                    "description": "Lista tabelas do banco",
                    "parameters": {},
                },
            ],
            "http": [
                {
                    "name": "get",
                    "description": "Faz requisição GET",
                    "parameters": {"url": "string"},
                },
                {
                    "name": "post",
                    "description": "Faz requisição POST",
                    "parameters": {"url": "string", "data": "object"},
                },
            ],
        }

        return mock_resources.get(server_name, [])

    async def call_resource(
        self,
        server_name: str,
        resource_name: str,
        parameters: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Chama um recurso MCP.

        Args:
            server_name: Nome do servidor.
            resource_name: Nome do recurso.
            parameters: Parâmetros da chamada.

        Returns:
            Resultado da chamada.
        """
        try:
            logger.info(
                f"Chamando recurso MCP: {server_name}.{resource_name}",
                extra={"parameters": parameters},
            )

            # Implementação mock - substituir por chamada real ao MCP
            result = await self._mock_call_resource(server_name, resource_name, parameters)

            logger.info(f"Recurso MCP executado com sucesso")
            return result

        except Exception as e:
            logger.error(
                f"Erro ao chamar recurso MCP: {str(e)}",
                extra={"error": str(e)},
            )
            return {
                "success": False,
                "error": str(e),
            }

    async def _mock_call_resource(
        self,
        server_name: str,
        resource_name: str,
        parameters: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Mock de chamada de recurso (substituir por implementação real).

        Args:
            server_name: Nome do servidor.
            resource_name: Nome do recurso.
            parameters: Parâmetros.

        Returns:
            Resultado mock.
        """
        # Simula delay de rede
        await asyncio.sleep(0.1)

        return {
            "success": True,
            "server": server_name,
            "resource": resource_name,
            "result": f"Mock result for {resource_name}",
            "parameters": parameters,
        }

    def is_connected(self, server_name: str) -> bool:
        """
        Verifica se está conectado a um servidor.

        Args:
            server_name: Nome do servidor.

        Returns:
            True se conectado.
        """
        return server_name in self._servers and self._servers[server_name].get("connected", False)

    def get_connected_servers(self) -> list[str]:
        """
        Retorna lista de servidores conectados.

        Returns:
            Lista de nomes de servidores.
        """
        return [
            name
            for name, info in self._servers.items()
            if info.get("connected", False)
        ]

    async def disconnect_all(self) -> None:
        """Desconecta de todos os servidores."""
        logger.info("Desconectando de todos os servidores MCP")
        servers = list(self._servers.keys())
        for server_name in servers:
            await self.disconnect_server(server_name)


@lru_cache
def get_mcp_client() -> MCPClient:
    """
    Retorna uma instância singleton do MCPClient.

    Returns:
        Instância configurada do MCPClient.
    """
    return MCPClient()

