"""
Ferramenta de calculadora matemática.
"""

import ast
import math
import operator
import re
from typing import Any

from pydantic import BaseModel, Field

from src.tools.base import BaseTool


class CalculatorInput(BaseModel):
    """Input para a calculadora."""

    expression: str = Field(..., description="Expressão matemática a calcular")


class CalculatorTool(BaseTool):
    """Ferramenta para cálculos matemáticos."""

    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return (
            "Calcula expressões matemáticas. Suporta operações básicas (+, -, *, /, **, %), "
            "funções (sqrt, abs, round, sin, cos, tan, log, exp) e constantes (pi, e)."
        )

    @property
    def parameters_schema(self) -> type[BaseModel]:
        return CalculatorInput

    def _safe_eval(self, expression: str) -> float | int:
        """
        Avalia expressão matemática de forma segura.

        Args:
            expression: Expressão matemática.

        Returns:
            Resultado da avaliação.

        Raises:
            ValueError: Se expressão for inválida.
        """
        # Remove espaços
        expression = expression.strip()

        # Substitui constantes
        expression = expression.replace("pi", str(math.pi))
        expression = expression.replace("e", str(math.e))

        # Substitui funções matemáticas
        math_functions = {
            "sqrt": math.sqrt,
            "abs": abs,
            "round": round,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "log": math.log,
            "exp": math.exp,
            "pow": pow,
        }

        # Parse a expressão
        try:
            node = ast.parse(expression, mode="eval")
        except SyntaxError as e:
            raise ValueError(f"Expressão inválida: {str(e)}")

        # Define operadores permitidos
        operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.FloorDiv: operator.floordiv,
            ast.Mod: operator.mod,
            ast.Pow: operator.pow,
            ast.USub: operator.neg,
            ast.UAdd: operator.pos,
        }

        def eval_node(node: ast.AST) -> Any:
            """Avalia um nó da AST."""
            if isinstance(node, ast.Constant):  # Números
                return node.value
            elif isinstance(node, ast.BinOp):  # Operadores binários
                left = eval_node(node.left)
                right = eval_node(node.right)
                op = operators.get(type(node.op))
                if op is None:
                    raise ValueError(f"Operador não suportado: {type(node.op).__name__}")
                return op(left, right)
            elif isinstance(node, ast.UnaryOp):  # Operadores unários
                operand = eval_node(node.operand)
                op = operators.get(type(node.op))
                if op is None:
                    raise ValueError(f"Operador não suportado: {type(node.op).__name__}")
                return op(operand)
            elif isinstance(node, ast.Call):  # Chamadas de função
                func_name = node.func.id if isinstance(node.func, ast.Name) else None
                if func_name not in math_functions:
                    raise ValueError(f"Função não suportada: {func_name}")
                args = [eval_node(arg) for arg in node.args]
                return math_functions[func_name](*args)
            elif isinstance(node, ast.Name):  # Nomes de variáveis
                raise ValueError(f"Variáveis não suportadas: {node.id}")
            else:
                raise ValueError(f"Tipo de nó não suportado: {type(node).__name__}")

        return eval_node(node.body)

    def _extract_math_expression(self, text: str) -> str:
        """
        Extrai expressão matemática de um texto.

        Args:
            text: Texto contendo expressão.

        Returns:
            Expressão matemática extraída.
        """
        # Procura por padrões matemáticos
        patterns = [
            r"(\d+[\+\-\*/\^]\d+)",  # Operações básicas
            r"(\d+\.?\d*)",  # Números
        ]

        # Tenta encontrar expressão completa
        # Remove palavras comuns
        text = re.sub(
            r"\b(quanto|é|de|da|do|que|o|a|calcular|calcule)\b",
            "",
            text,
            flags=re.IGNORECASE,
        )

        # Remove espaços extras
        text = " ".join(text.split())

        # Se contém apenas números e operadores, retorna
        if re.match(r"^[\d\.\+\-\*/\(\)\s\^]+$", text):
            return text.replace("^", "**")  # Converte ^ para **

        # Senão, retorna o texto original
        return text

    def _run(self, expression: str) -> dict[str, Any]:
        """Executa cálculo (síncrono)."""
        try:
            # Extrai expressão matemática
            clean_expr = self._extract_math_expression(expression)

            # Avalia
            result = self._safe_eval(clean_expr)

            return {
                "success": True,
                "result": result,
                "expression": clean_expr,
                "tool": self.name,
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Erro ao calcular: {str(e)}",
                "expression": expression,
                "tool": self.name,
            }

    async def _arun(self, expression: str) -> dict[str, Any]:
        """Executa cálculo (assíncrono)."""
        # Calculator é síncrono, apenas chama versão sync
        return self._run(expression)

