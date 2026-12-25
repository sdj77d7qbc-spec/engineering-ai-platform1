from dataclasses import dataclass
from typing import Protocol, Any

@dataclass(frozen=True)
class AdapterStatus:
    software: str
    configured_version: str
    detected: bool
    connected: bool
    message: str
    capabilities: tuple[str, ...] = ()

class EngineeringAdapter(Protocol):
    def preflight(self) -> AdapterStatus: ...
    def read_model_summary(self) -> dict[str, Any]: ...
