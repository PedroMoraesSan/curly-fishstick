"""Ferramenta de busca web."""
import httpx
from typing import Dict, Any, List
from . import BaseTool, register_tool


class WebSearchTool(BaseTool):
    """Ferramenta para busca na web usando DuckDuckGo."""
    
    def __init__(self):
        super().__init__(
            name="web_search",
            description="Busca informações na web. Use para obter informações atualizadas, notícias ou dados que não estão no conhecimento base."
        )
        self.base_url = "https://html.duckduckgo.com/html"
    
    def run(self, query: str, max_results: int = 3) -> Dict[str, Any]:
        """
        Executa busca na web.
        
        Args:
            query: Termo de busca
            max_results: Número máximo de resultados (padrão: 3)
        
        Returns:
            Dicionário com resultados da busca
        """
        try:
            # Simulação de busca - em produção, usar DuckDuckGo API ou similar
            # Por enquanto retorna resultados mockados para evitar rate limits
            results = [
                {
                    "title": f"Resultado 1 para: {query}",
                    "url": "https://example.com",
                    "snippet": f"Informações relevantes sobre {query}..."
                },
                {
                    "title": f"Resultado 2 para: {query}",
                    "url": "https://example.com",
                    "snippet": f"Mais detalhes sobre {query}..."
                }
            ]
            
            return {
                "success": True,
                "query": query,
                "results": results[:max_results],
                "count": len(results[:max_results])
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_parameters(self) -> Dict[str, Any]:
        """Retorna o schema dos parâmetros."""
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Termo de busca para pesquisar na web"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Número máximo de resultados (padrão: 3)",
                    "default": 3
                }
            },
            "required": ["query"]
        }


# Registra a ferramenta automaticamente
_web_search_tool = WebSearchTool()
register_tool(_web_search_tool)
