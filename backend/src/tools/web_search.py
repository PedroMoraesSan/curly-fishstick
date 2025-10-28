"""
Ferramenta de busca web usando DuckDuckGo.
"""

from typing import Any

from duckduckgo_search import DDGS
from pydantic import BaseModel, Field

from src.config import get_settings
from src.tools.base import BaseTool


class WebSearchInput(BaseModel):
    """Input para busca web."""

    query: str = Field(..., description="Query de busca")
    max_results: int | None = Field(None, description="Número máximo de resultados")


class WebSearchTool(BaseTool):
    """Ferramenta de busca na web."""

    @property
    def name(self) -> str:
        return "web_search"

    @property
    def description(self) -> str:
        return (
            "Busca informações na web usando DuckDuckGo. "
            "Útil para encontrar informações atualizadas, notícias, ou dados não disponíveis localmente."
        )

    @property
    def parameters_schema(self) -> type[BaseModel]:
        return WebSearchInput

    def _run(self, query: str, max_results: int | None = None) -> dict[str, Any]:
        """Executa busca web (síncrono)."""
        settings = get_settings()
        max_results = max_results or settings.web_search_max_results

        try:
            self.logger.info(f"Buscando na web: {query}")

            # Inicializa cliente DuckDuckGo
            ddgs = DDGS()

            # Realiza busca
            results = list(ddgs.text(query, max_results=max_results))

            # Formata resultados
            formatted_results = []
            for i, result in enumerate(results, 1):
                formatted_results.append(
                    {
                        "position": i,
                        "title": result.get("title", ""),
                        "snippet": result.get("body", ""),
                        "url": result.get("href", ""),
                    }
                )

            self.logger.info(f"Encontrados {len(formatted_results)} resultados")

            return {
                "success": True,
                "query": query,
                "num_results": len(formatted_results),
                "results": formatted_results,
                "tool": self.name,
            }

        except Exception as e:
            self.logger.error(f"Erro na busca web: {str(e)}")
            return {
                "success": False,
                "error": f"Erro ao buscar: {str(e)}",
                "query": query,
                "tool": self.name,
            }

    async def _arun(self, query: str, max_results: int | None = None) -> dict[str, Any]:
        """Executa busca web (assíncrono)."""
        # DuckDuckGo search é síncrono, apenas chama versão sync
        return self._run(query, max_results)

