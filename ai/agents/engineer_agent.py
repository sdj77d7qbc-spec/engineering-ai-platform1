"""An agent that answers engineering questions using the calc libraries as tools."""
from __future__ import annotations

from ai.providers.base import LLMProvider


class EngineerAgent:
    def __init__(self, provider: LLMProvider) -> None:
        self.provider = provider

    def ask(self, question: str) -> str:
        # TODO: tool-calling loop over engineering.* functions
        return self.provider.complete(question)
