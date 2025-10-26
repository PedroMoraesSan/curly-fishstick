"""Ferramenta de data e hora."""
from datetime import datetime, timezone
from typing import Dict, Any
from . import BaseTool, register_tool


class DateTimeTool(BaseTool):
    """Ferramenta para obter informações de data e hora."""
    
    def __init__(self):
        super().__init__(
            name="datetime",
            description="Obtém informações atuais de data, hora e fuso horário."
        )
    
    def run(self, format: str = "iso") -> Dict[str, Any]:
        """
        Retorna informações de data e hora.
        
        Args:
            format: Formato desejado ('iso', 'human', 'timestamp')
        
        Returns:
            Dicionário com informações de data e hora
        """
        try:
            now = datetime.now(timezone.utc)
            
            formats = {
                "iso": now.isoformat(),
                "human": now.strftime("%d/%m/%Y %H:%M:%S UTC"),
                "timestamp": str(now.timestamp())
            }
            
            return {
                "success": True,
                "datetime": formats.get(format, formats["iso"]),
                "date": now.strftime("%d/%m/%Y"),
                "time": now.strftime("%H:%M:%S"),
                "timezone": str(now.tzinfo),
                "year": now.year,
                "month": now.month,
                "day": now.day,
                "hour": now.hour,
                "minute": now.minute,
                "second": now.second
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
                "format": {
                    "type": "string",
                    "description": "Formato desejado: 'iso', 'human' ou 'timestamp'",
                    "enum": ["iso", "human", "timestamp"],
                    "default": "iso"
                }
            },
            "required": []
        }


# Registra a ferramenta automaticamente
_datetime_tool = DateTimeTool()
register_tool(_datetime_tool)
