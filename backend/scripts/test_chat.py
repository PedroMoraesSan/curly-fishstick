#!/usr/bin/env python3
"""
Script para testar o chatbot via linha de comando.

Uso:
    python scripts/test_chat.py "Sua mensagem aqui"
"""

import asyncio
import sys
from pathlib import Path

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.graph.workflow import build_graph, create_initial_state
from src.utils.helpers import generate_session_id
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def test_chat(message: str) -> None:
    """
    Testa o chatbot com uma mensagem.

    Args:
        message: Mensagem para enviar.
    """
    print("=" * 60)
    print("🤖 LangGraph Chatbot - Teste CLI")
    print("=" * 60)
    print(f"\n💬 Usuário: {message}\n")

    try:
        # Constrói grafo
        logger.info("Construindo grafo...")
        graph = build_graph()

        # Cria estado inicial
        session_id = generate_session_id()
        initial_state = create_initial_state(
            user_message=message,
            session_id=session_id,
        )

        # Executa
        logger.info("Executando workflow...")
        result = await graph.ainvoke(initial_state)

        # Exibe resposta
        response = result.get("final_response", "Sem resposta")
        metadata = result.get("metadata", {})

        print("🤖 Assistente:")
        print("-" * 60)
        print(response)
        print("-" * 60)

        # Exibe metadata
        print("\n📊 Metadata:")
        for key, value in metadata.items():
            print(f"  {key}: {value}")

        print("\n" + "=" * 60)

    except Exception as e:
        logger.error(f"Erro: {str(e)}")
        print(f"\n❌ Erro: {str(e)}")


def main():
    """Função principal."""
    if len(sys.argv) < 2:
        print("Uso: python scripts/test_chat.py \"Sua mensagem\"")
        print("\nExemplos:")
        print('  python scripts/test_chat.py "Olá!"')
        print('  python scripts/test_chat.py "Quanto é 5 + 3?"')
        print('  python scripts/test_chat.py "O que é Python?"')
        sys.exit(1)

    message = " ".join(sys.argv[1:])
    asyncio.run(test_chat(message))


if __name__ == "__main__":
    main()

