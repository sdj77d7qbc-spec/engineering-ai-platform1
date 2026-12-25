"""Anthropic Claude provider (stub wiring)."""
from __future__ import annotations

from ai.providers.base import LLMProvider


class AnthropicProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "claude-sonnet-5-5") -> None:
        self.api_key = api_key
        self.model = model

    def complete(self, prompt: str, **kwargs: object) -> str:
        # from anthropic import Anthropic
        # client = Anthropic(api_key=self.api_key)
        # ... messages.create(...)
        raise NotImplementedError("Wire up the anthropic SDK and return the text")
