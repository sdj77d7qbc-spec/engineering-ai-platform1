"""robot integration client (stub).

Wraps the robot API/SDK. Real implementation requires the vendor SDK and a
licensed installation; this stub defines the interface only.
"""
from __future__ import annotations


class RobotClient:
    def __init__(self, endpoint: str | None = None) -> None:
        self.endpoint = endpoint

    def connect(self) -> None:
        raise NotImplementedError("robot SDK integration not yet implemented")

    def export_model(self, path: str) -> None:
        raise NotImplementedError
