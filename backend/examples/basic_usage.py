"""
Exemplo básico de uso do LangGraph Chatbot Backend.

Este exemplo demonstra como usar o sistema programaticamente.
"""

import asyncio
import sys
from pathlib import Path

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.graph.workflow import build_graph, create_initial_state
from src.utils.helpers import generate_session_id


async def exemplo_basico():
    """Exemplo de uso básico do chatbot."""
    print("=" * 60)
    print("🤖 Exemplo Básico - LangGraph Chatbot")
    print("=" * 60)

    # Constrói o grafo (compile apenas uma vez)
    print("\n📦 Construindo grafo LangGraph...")
    graph = build_graph()
    print("✅ Grafo construído!")

    # ID da sessão
    session_id = generate_session_id()

    # Exemplo 1: Pergunta simples
    print("\n" + "=" * 60)
    print("Exemplo 1: Pergunta Simples")
    print("=" * 60)

    state1 = create_initial_state(
        user_message="Olá! Como você está?",
        session_id=session_id,
    )

    result1 = await graph.ainvoke(state1)
    print(f"\n👤 Usuário: Olá! Como você está?")
    print(f"🤖 Assistente: {result1['final_response']}")
    print(f"📊 Classificação: {result1['metadata'].get('classification', 'N/A')}")

    # Exemplo 2: Calculadora
    print("\n" + "=" * 60)
    print("Exemplo 2: Usando Calculadora")
    print("=" * 60)

    state2 = create_initial_state(
        user_message="Quanto é 15 * 25?",
        session_id=session_id,
    )

    result2 = await graph.ainvoke(state2)
    print(f"\n👤 Usuário: Quanto é 15 * 25?")
    print(f"🤖 Assistente: {result2['final_response']}")
    print(f"🔧 Tool usada: {result2['metadata'].get('tools_used', [])}")

    # Exemplo 3: RAG (se houver documentos)
    print("\n" + "=" * 60)
    print("Exemplo 3: Usando RAG")
    print("=" * 60)

    state3 = create_initial_state(
        user_message="O que você sabe sobre Python?",
        session_id=session_id,
    )

    result3 = await graph.ainvoke(state3)
    print(f"\n👤 Usuário: O que você sabe sobre Python?")
    print(f"🤖 Assistente: {result3['final_response']}")
    print(f"📚 Docs encontrados: {result3['metadata'].get('rag_docs_count', 0)}")

    print("\n" + "=" * 60)
    print("✨ Exemplos concluídos!")
    print("=" * 60)


async def exemplo_rag_upload():
    """Exemplo de como adicionar documentos ao RAG."""
    print("\n" + "=" * 60)
    print("📚 Exemplo - Upload de Documentos")
    print("=" * 60)

    from src.rag import DocumentLoader, get_vectorstore

    # Inicializa componentes
    loader = DocumentLoader()
    vectorstore = get_vectorstore()

    # Documento de exemplo
    conteudo = """
    Python é uma linguagem de programação de alto nível, interpretada e de propósito geral.
    Foi criada por Guido van Rossum e lançada em 1991.
    
    Principais características:
    - Sintaxe clara e legível
    - Tipagem dinâmica
    - Suporte a múltiplos paradigmas (orientado a objetos, funcional, procedural)
    - Grande biblioteca padrão
    - Comunidade ativa e vasto ecossistema de pacotes
    """

    # Processa documento
    print("\n📄 Processando documento...")
    docs = loader.load_text_content(
        content=conteudo,
        metadata={"source": "exemplo_python.txt", "language": "pt-br"},
    )

    # Adiciona ao vector store
    print(f"➕ Adicionando {len(docs)} chunks ao vector store...")
    texts = [doc["content"] for doc in docs]
    metadatas = [doc["metadata"] for doc in docs]

    vectorstore.add_documents(texts=texts, metadatas=metadatas)

    # Verifica estatísticas
    stats = vectorstore.get_stats()
    print(f"✅ Documento adicionado!")
    print(f"📊 Total de documentos no sistema: {stats['document_count']}")

    # Testa busca
    print("\n🔍 Testando busca...")
    from src.rag import DocumentRetriever

    retriever = DocumentRetriever()
    results = retriever.retrieve("O que é Python?", top_k=2)

    print(f"📚 Encontrados {len(results)} documentos relevantes:")
    for i, doc in enumerate(results, 1):
        print(f"\n  Documento {i}:")
        print(f"  Fonte: {doc['metadata'].get('source', 'N/A')}")
        print(f"  Conteúdo: {doc['content'][:100]}...")


async def exemplo_tools():
    """Exemplo de uso direto das ferramentas."""
    print("\n" + "=" * 60)
    print("🔧 Exemplo - Uso Direto de Tools")
    print("=" * 60)

    from src.tools import get_tool

    # Calculator
    print("\n1️⃣ Calculator Tool")
    calc = get_tool("calculator")
    result = await calc.arun(expression="(10 + 5) * 2 - 3")
    print(f"   Expressão: (10 + 5) * 2 - 3")
    print(f"   Resultado: {result['result']}")

    # Web Search
    print("\n2️⃣ Web Search Tool")
    search = get_tool("web_search")
    result = await search.arun(query="Python programming", max_results=2)
    print(f"   Query: Python programming")
    print(f"   Resultados encontrados: {result['num_results']}")
    if result["success"]:
        for i, res in enumerate(result["results"][:2], 1):
            print(f"   {i}. {res['title']}")

    # Database
    print("\n3️⃣ Database Tool")
    db = get_tool("database")
    result = await db.arun(query="SELECT 1 as test_column")
    print(f"   Query: SELECT 1 as test_column")
    print(f"   Resultado: {result.get('results', [])}")


async def main():
    """Função principal."""
    print("\n🚀 Iniciando exemplos do LangGraph Chatbot\n")

    try:
        # Exemplo básico
        await exemplo_basico()

        # Exemplo RAG
        await exemplo_rag_upload()

        # Exemplo ferramentas
        await exemplo_tools()

        print("\n✨ Todos os exemplos executados com sucesso!")

    except Exception as e:
        print(f"\n❌ Erro: {str(e)}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())

