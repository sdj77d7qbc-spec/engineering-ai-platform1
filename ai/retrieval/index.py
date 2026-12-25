"""Document retrieval / RAG index (stub)."""
from __future__ import annotations


class RetrievalIndex:
    def add(self, doc_id: str, text: str) -> None:
        raise NotImplementedError

    def search(self, query: str, k: int = 5) -> list[str]:
        raise NotImplementedError
