"""Módulo de LLM (Large Language Models)."""

from .prompts import (
    CLASSIFIER_PROMPT,
    FINAL_RESPONSE_PROMPT,
    RAG_PROMPT,
    TOOL_PROMPT,
)
from .provider import GroqLLM, get_llm

__all__ = [
    "GroqLLM",
    "get_llm",
    "CLASSIFIER_PROMPT",
    "RAG_PROMPT",
    "TOOL_PROMPT",
    "FINAL_RESPONSE_PROMPT",
]

