"""
Testes para sistema RAG.
"""

import pytest

from src.rag.document_loader import DocumentLoader


def test_document_loader_initialization():
    """Testa inicialização do document loader."""
    loader = DocumentLoader(chunk_size=500, chunk_overlap=50)

    assert loader.chunk_size == 500
    assert loader.chunk_overlap == 50


def test_load_text_content():
    """Testa processamento de conteúdo textual."""
    loader = DocumentLoader(chunk_size=100, chunk_overlap=20)

    content = "Este é um texto de teste. " * 20  # Texto longo
    docs = loader.load_text_content(content, metadata={"source": "test"})

    assert len(docs) > 0
    assert all("content" in doc for doc in docs)
    assert all("metadata" in doc for doc in docs)
    assert docs[0]["metadata"]["source"] == "test"


def test_extract_math_expression():
    """Testa extração de expressões matemáticas."""
    from src.tools.calculator import CalculatorTool

    calc = CalculatorTool()

    expr = calc._extract_math_expression("quanto é 5 + 3?")
    assert "5" in expr and "3" in expr


@pytest.mark.asyncio
async def test_calculator_tool():
    """Testa ferramenta calculadora."""
    from src.tools.calculator import CalculatorTool

    calc = CalculatorTool()

    result = await calc.arun(expression="2 + 2")

    assert result["success"] is True
    assert result["result"] == 4


def test_calculator_tool_complex():
    """Testa calculadora com expressão complexa."""
    from src.tools.calculator import CalculatorTool

    calc = CalculatorTool()

    result = calc.run(expression="(10 + 5) * 2")

    assert result["success"] is True
    assert result["result"] == 30


def test_calculator_tool_error():
    """Testa calculadora com expressão inválida."""
    from src.tools.calculator import CalculatorTool

    calc = CalculatorTool()

    result = calc.run(expression="invalid expression!@#")

    assert result["success"] is False
    assert "error" in result

