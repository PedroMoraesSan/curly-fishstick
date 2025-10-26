"""Ferramenta de calculadora."""
import re
from typing import Dict, Any
from . import BaseTool, register_tool


class CalculatorTool(BaseTool):
    """Ferramenta para cálculo de expressões matemáticas."""
    
    def __init__(self):
        super().__init__(
            name="calculator",
            description="Calcula expressões matemáticas. Suporta operações básicas (+, -, *, /, **), constantes (pi, e) e funções (sqrt, abs, round)."
        )
    
    def run(self, expression: str) -> Dict[str, Any]:
        """
        Executa cálculo de expressão matemática.
        
        Args:
            expression: Expressão matemática a ser calculada
        
        Returns:
            Dicionário com resultado do cálculo
        """
        try:
            # Limpa e prepara a expressão
            expression = expression.strip()
            
            # Substitui constantes
            expression = expression.replace("pi", "3.14159265359")
            expression = expression.replace("e", "2.71828182846")
            
            # Substitui funções
            expression = re.sub(r'sqrt\(([^)]+)\)', r'(\1)**0.5', expression)
            expression = re.sub(r'abs\(([^)]+)\)', r'abs(\1)', expression)
            expression = re.sub(r'round\(([^)]+)\)', r'round(\1)', expression)
            
            # Validação de segurança - apenas caracteres permitidos
            allowed_chars = r'[0-9+\-*/.()**\s]'
            if not re.match(rf'^{allowed_chars}+$', expression.replace(' ', '')):
                return {
                    "success": False,
                    "error": "Expressão contém caracteres inválidos"
                }
            
            # Calcula resultado
            result = eval(expression)
            
            return {
                "success": True,
                "expression": expression,
                "result": result
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Erro ao calcular: {str(e)}"
            }
    
    def get_parameters(self) -> Dict[str, Any]:
        """Retorna o schema dos parâmetros."""
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Expressão matemática a ser calculada (ex: '2 + 2', 'sqrt(16)', 'pi * 5')"
                }
            },
            "required": ["expression"]
        }


# Registra a ferramenta automaticamente
_calculator_tool = CalculatorTool()
register_tool(_calculator_tool)
