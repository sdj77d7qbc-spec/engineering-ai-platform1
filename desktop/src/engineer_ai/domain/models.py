from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Project:
    id: int
    code: str
    name: str
    client: str
    location: str
    design_basis: str
    created_at: datetime


@dataclass(frozen=True)
class CalculationRecord:
    id: int
    project_id: int
    discipline: str
    title: str
    inputs_json: str
    assumptions: str
    results: str
    status: str
    created_at: datetime
