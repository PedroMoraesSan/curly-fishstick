"""
Exemplo de cliente da API REST.

Demonstra como consumir a API via HTTP.
"""

import requests
from typing import Any


class ChatbotClient:
    """Cliente para interagir com a API do chatbot."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Inicializa o cliente.

        Args:
            base_url: URL base da API.
        """
        self.base_url = base_url
        self.session = requests.Session()

    def health_check(self) -> dict[str, Any]:
        """Verifica saúde da API."""
        response = self.session.get(f"{self.base_url}/api/health")
        response.raise_for_status()
        return response.json()

    def chat(
        self,
        message: str,
        session_id: str | None = None,
        use_rag: bool = True,
        use_tools: bool = True,
    ) -> dict[str, Any]:
        """
        Envia mensagem ao chatbot.

        Args:
            message: Mensagem do usuário.
            session_id: ID da sessão (opcional).
            use_rag: Se deve usar RAG.
            use_tools: Se deve usar ferramentas.

        Returns:
            Resposta do chatbot.
        """
        payload = {
            "message": message,
            "use_rag": use_rag,
            "use_tools": use_tools,
        }

        if session_id:
            payload["session_id"] = session_id

        response = self.session.post(f"{self.base_url}/api/chat", json=payload)
        response.raise_for_status()
        return response.json()

    def upload_document(self, content: str, metadata: dict | None = None) -> dict[str, Any]:
        """
        Faz upload de documento.

        Args:
            content: Conteúdo do documento.
            metadata: Metadados opcionais.

        Returns:
            Resultado do upload.
        """
        payload = {"content": content}

        if metadata:
            payload["metadata"] = metadata

        response = self.session.post(f"{self.base_url}/api/documents/upload", json=payload)
        response.raise_for_status()
        return response.json()

    def get_stats(self) -> dict[str, Any]:
        """Obtém estatísticas do vector store."""
        response = self.session.get(f"{self.base_url}/api/documents/stats")
        response.raise_for_status()
        return response.json()

    def list_tools(self) -> dict[str, Any]:
        """Lista ferramentas disponíveis."""
        response = self.session.get(f"{self.base_url}/api/tools")
        response.raise_for_status()
        return response.json()


def exemplo_uso():
    """Exemplo de uso do cliente."""
    print("=" * 60)
    print("🔌 Exemplo - Cliente API REST")
    print("=" * 60)

    # Cria cliente
    client = ChatbotClient()

    try:
        # 1. Health check
        print("\n1️⃣ Health Check")
        health = client.health_check()
        print(f"   Status: {health['status']}")
        print(f"   Versão: {health['version']}")

        # 2. Listar ferramentas
        print("\n2️⃣ Ferramentas Disponíveis")
        tools = client.list_tools()
        print(f"   Total: {tools['count']}")
        for tool in tools["tools"]:
            print(f"   - {tool['name']}: {tool['description']}")

        # 3. Upload de documento
        print("\n3️⃣ Upload de Documento")
        doc_result = client.upload_document(
            content="FastAPI é um framework web moderno e rápido para Python.",
            metadata={"source": "exemplo_fastapi.txt"},
        )
        print(f"   Sucesso: {doc_result['success']}")
        print(f"   Chunks: {doc_result['num_chunks']}")

        # 4. Estatísticas
        print("\n4️⃣ Estatísticas do Vector Store")
        stats = client.get_stats()
        print(f"   Coleção: {stats['collection_name']}")
        print(f"   Documentos: {stats['document_count']}")

        # 5. Chat simples
        print("\n5️⃣ Chat - Pergunta Simples")
        response = client.chat("Olá!")
        print(f"   Usuário: Olá!")
        print(f"   Bot: {response['response']}")
        print(f"   Classificação: {response['metadata'].get('classification', 'N/A')}")

        # 6. Chat com calculadora
        print("\n6️⃣ Chat - Calculadora")
        response = client.chat("Quanto é 25 * 4?")
        print(f"   Usuário: Quanto é 25 * 4?")
        print(f"   Bot: {response['response']}")
        print(f"   Tools: {response['metadata'].get('tools_used', [])}")

        # 7. Chat com RAG
        print("\n7️⃣ Chat - RAG")
        response = client.chat("O que é FastAPI?")
        print(f"   Usuário: O que é FastAPI?")
        print(f"   Bot: {response['response']}")
        print(f"   Docs: {response['metadata'].get('rag_docs_count', 0)}")

        print("\n" + "=" * 60)
        print("✅ Todos os exemplos executados com sucesso!")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("\n❌ Erro: Não foi possível conectar à API")
        print("   Certifique-se de que o servidor está rodando:")
        print("   poetry run python src/main.py")

    except Exception as e:
        print(f"\n❌ Erro: {str(e)}")


if __name__ == "__main__":
    exemplo_uso()

