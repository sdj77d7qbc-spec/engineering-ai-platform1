"""tekla integration client (stub).

Wraps the tekla API/SDK. Real implementation requires the vendor SDK and a
licensed installation; this stub defines the interface only.
"""
from __future__ import annotations


class TeklaClient:
    def __init__(self, endpoint: str | None = None) -> None:
        self.endpoint = endpoint

    def connect(self) -> None:
        raise NotImplementedError("tekla SDK integration not yet implemented")

    def export_model(self, path: str) -> None:
        raise NotImplementedError
