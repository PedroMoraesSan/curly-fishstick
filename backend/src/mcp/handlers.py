"""
Handlers para processar requisições e respostas MCP.
"""

from typing import Any

from src.mcp.client import get_mcp_client
from src.utils.logger import get_logger

logger = get_logger(__name__)


class MCPHandler:
    """Handler para operações MCP."""

    def __init__(self) -> None:
        """Inicializa o handler."""
        self.client = get_mcp_client()
        self._response_cache: dict[str, Any] = {}

    async def list_all_resources(self) -> dict[str, Any]:
        """
        Lista todos os recursos disponíveis de todos os servidores.

        Returns:
            Dicionário com recursos por servidor.
        """
        try:
            logger.info("Listando todos os recursos MCP")

            # Garante que está conectado
            await self.client.connect_all_servers()

            # Lista recursos de cada servidor
            connected_servers = self.client.get_connected_servers()
            all_resources = {}

            for server_name in connected_servers:
                resources = await self.client.list_resources(server_name)
                all_resources[server_name] = resources

            logger.info(
                f"Recursos listados de {len(connected_servers)} servidores",
                extra={"num_servers": len(connected_servers)},
            )

            return {
                "success": True,
                "servers": connected_servers,
                "resources": all_resources,
            }

        except Exception as e:
            logger.error(f"Erro ao listar recursos: {str(e)}")
            return {
                "success": False,
                "error": str(e),
            }

    async def call_resource(
        self,
        server_name: str,
        resource_name: str,
        parameters: dict[str, Any],
        use_cache: bool = False,
    ) -> dict[str, Any]:
        """
        Chama um recurso MCP.

        Args:
            server_name: Nome do servidor.
            resource_name: Nome do recurso.
            parameters: Parâmetros da chamada.
            use_cache: Se deve usar cache.

        Returns:
            Resultado da chamada.
        """
        cache_key = f"{server_name}.{resource_name}.{str(parameters)}"

        # Verifica cache
        if use_cache and cache_key in self._response_cache:
            logger.debug("Resposta recuperada do cache")
            return self._response_cache[cache_key]

        try:
            logger.info(f"Chamando recurso: {server_name}.{resource_name}")

            # Verifica se está conectado
            if not self.client.is_connected(server_name):
                await self.client.connect_all_servers()

            # Chama recurso
            result = await self.client.call_resource(
                server_name=server_name,
                resource_name=resource_name,
                parameters=parameters,
            )

            # Armazena no cache se solicitado
            if use_cache and result.get("success"):
                self._response_cache[cache_key] = result

            return result

        except Exception as e:
            logger.error(f"Erro ao chamar recurso: {str(e)}")
            return {
                "success": False,
                "error": str(e),
            }

    def process_response(self, response: dict[str, Any]) -> str:
        """
        Processa resposta MCP para formato legível.

        Args:
            response: Resposta do MCP.

        Returns:
            String formatada.
        """
        if not response.get("success"):
            error = response.get("error", "Erro desconhecido")
            return f"Erro ao executar recurso MCP: {error}"

        result = response.get("result", "")
        return str(result)

    def clear_cache(self) -> None:
        """Limpa o cache de respostas."""
        cache_size = len(self._response_cache)
        self._response_cache.clear()
        logger.info(f"Cache MCP limpo ({cache_size} itens removidos)")

    def get_cache_size(self) -> int:
        """Retorna o tamanho do cache."""
        return len(self._response_cache)

