"""
Ferramenta de consulta a banco de dados SQLite (read-only).
"""

import re
import sqlite3
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator

from src.config import get_settings
from src.tools.base import BaseTool


class DatabaseInput(BaseModel):
    """Input para consulta de banco."""

    query: str = Field(..., description="Query SQL (SELECT apenas)")

    @field_validator("query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        """Valida que a query é read-only."""
        v_upper = v.upper().strip()

        # Permite apenas SELECT
        if not v_upper.startswith("SELECT"):
            raise ValueError("Apenas queries SELECT são permitidas")

        # Proíbe comandos perigosos
        dangerous = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "TRUNCATE"]
        for keyword in dangerous:
            if keyword in v_upper:
                raise ValueError(f"Comando {keyword} não é permitido")

        return v


class DatabaseTool(BaseTool):
    """Ferramenta de consulta read-only a banco SQLite."""

    def __init__(self) -> None:
        super().__init__()
        settings = get_settings()
        self.db_path = settings.sqlite_db_path_absolute

        # Garante que o banco existe (cria vazio se não existir)
        self._ensure_db_exists()

    def _ensure_db_exists(self) -> None:
        """Garante que o banco de dados existe."""
        if not Path(self.db_path).exists():
            self.logger.info(f"Criando banco de dados em {self.db_path}")
            conn = sqlite3.connect(self.db_path)
            conn.close()

    @property
    def name(self) -> str:
        return "database"

    @property
    def description(self) -> str:
        return (
            "Executa consultas SQL read-only em banco de dados SQLite. "
            "Apenas comandos SELECT são permitidos."
        )

    @property
    def parameters_schema(self) -> type[BaseModel]:
        return DatabaseInput

    def _run(self, query: str) -> dict[str, Any]:
        """Executa query SQL (síncrono)."""
        try:
            self.logger.info(f"Executando query SQL: {query[:100]}...")

            # Conecta ao banco
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Permite acessar colunas por nome
            cursor = conn.cursor()

            # Executa query
            cursor.execute(query)
            rows = cursor.fetchall()

            # Formata resultados
            results = []
            columns = [description[0] for description in cursor.description] if rows else []

            for row in rows:
                results.append(dict(zip(columns, row)))

            conn.close()

            self.logger.info(f"Query executada: {len(results)} linhas retornadas")

            return {
                "success": True,
                "query": query,
                "num_rows": len(results),
                "columns": columns,
                "results": results,
                "tool": self.name,
            }

        except sqlite3.Error as e:
            self.logger.error(f"Erro SQL: {str(e)}")
            return {
                "success": False,
                "error": f"Erro SQL: {str(e)}",
                "query": query,
                "tool": self.name,
            }
        except Exception as e:
            self.logger.error(f"Erro ao executar query: {str(e)}")
            return {
                "success": False,
                "error": f"Erro: {str(e)}",
                "query": query,
                "tool": self.name,
            }

    async def _arun(self, query: str) -> dict[str, Any]:
        """Executa query SQL (assíncrono)."""
        # SQLite3 padrão é síncrono, poderia usar aiosqlite para async real
        # Por simplicidade, usa versão sync
        return self._run(query)

