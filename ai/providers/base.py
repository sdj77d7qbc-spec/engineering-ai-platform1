"""LLM provider abstraction."""
from __future__ import annotations

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    def complete(self, prompt: str, **kwargs: object) -> str: ...


class EchoProvider(LLMProvider):
    """No-network placeholder provider used in tests/dev."""

    def complete(self, prompt: str, **kwargs: object) -> str:
        return f"[echo] {prompt}"
